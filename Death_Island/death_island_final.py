"""Final edition services. Checkpoints restart the current level, not mid-combat."""
import json, math, os, time
from collections import deque
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'final_data'
FIELDS = ('level','exp','exp_to_next_level','max_hp','hp','max_mp','mp','base_attack_damage','attack_damage')
ITEMS = ('HEALTH POTION','ELECTRONIC CHIP','MAP','WOOD','METAL','SUPER POTION','ENERGY BATTERY','IRON SWORD','GPS DEVICE')
DEFAULTS = dict(sfx=.8,music=.5,muted=False,shake=True,fps=60)


def write_json(path, value):
    tmp = path.with_suffix('.tmp')
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tmp.open('w',encoding='utf-8') as f:
            json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False)
            f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
        return True
    except (OSError, ValueError, TypeError) as e:
        print('Không thể lưu:',e)
        return False
    finally:
        try: tmp.unlink(missing_ok=True)
        except OSError: pass


def read_json(path):
    try:
        if path.stat().st_size > 256000: return None
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError,ValueError,UnicodeError): return None


def number(value, lo, hi):
    return type(value) in (int,float) and math.isfinite(value) and lo <= value <= hi


def validate_checkpoint(d):
    if not isinstance(d,dict) or d.get('version')!=1: return False
    level=d.get('stage'); p=d.get('player'); inv=d.get('inventory'); rewards=d.get('rewards')
    if type(level) is not int or not 1<=level<=4: return False
    if not isinstance(p,dict) or not all(number(p.get(k),0,100000) for k in FIELDS): return False
    if not all(type(p[k]) is int for k in ('level','exp_to_next_level','max_hp','max_mp','base_attack_damage','attack_damage')): return False
    if not (1<=p['level']<=100 and 0<=p['exp']<p['exp_to_next_level'] and 0<p['hp']<=p['max_hp'] and 0<=p['mp']<=p['max_mp'] and p['base_attack_damage']>0): return False
    if not isinstance(inv,dict) or not all(k in ITEMS and type(v) is int and 0<=v<=100000 for k,v in inv.items()): return False
    if p.get('equipped_weapon') not in (None,'IRON SWORD'): return False
    if p.get('equipped_weapon')=='IRON SWORD' and inv.get('IRON SWORD',0)<1: return False
    if p['attack_damage']!=p['base_attack_damage']+(10 if p.get('equipped_weapon') else 0): return False
    if type(p.get('boost')) is not bool or p['boost']!=(level==4): return False
    return isinstance(rewards,list) and len(rewards)==4 and all(type(x) is bool for x in rewards)


def snapshot(stage,player,inventory,npcs):
    p={k:getattr(player,k) for k in FIELDS}
    p.update(equipped_weapon=player.equipped_weapon,boost=bool(getattr(player,'_day17_final_boost',False)))
    return dict(version=1,stage=stage,player=p,inventory={k:int(inventory.get(k,0)) for k in ITEMS},rewards=[bool(npcs[i].reward_given) for i in range(1,5)])


def save_checkpoint(stage,player,inventory,npcs):
    d=snapshot(stage,player,inventory,npcs)
    return validate_checkpoint(d) and write_json(DATA/'checkpoint.json',d)


def load_checkpoint():
    d=read_json(DATA/'checkpoint.json')
    return d if validate_checkpoint(d) else None


def restore_player(d,player,inventory,npcs):
    if not validate_checkpoint(d): raise ValueError('Invalid checkpoint')
    p=d['player']
    for k in FIELDS: setattr(player,k,p[k])
    player.equipped_weapon=p.get('equipped_weapon')
    player._day17_final_boost=p['boost']
    inventory.clear(); inventory.update(d['inventory'])
    for i in range(1,5): npcs[i].reward_given=d['rewards'][i-1]


def load_settings():
    data=read_json(DATA/'settings.json'); out=DEFAULTS.copy()
    if not isinstance(data,dict): return out
    for k in ('sfx','music'):
        if number(data.get(k),0,1): out[k]=float(data[k])
    for k in ('muted','shake'):
        if type(data.get(k)) is bool: out[k]=data[k]
    if type(data.get('fps')) is int and data['fps'] in (30,60): out['fps']=data['fps']
    return out


def save_settings(sfx,hud,fps):
    return write_json(DATA/'settings.json',dict(sfx=sfx.sfx_volume,music=sfx.music_volume,muted=bool(sfx.muted),shake=bool(hud.shake_enabled),fps=fps))


class FrameStats:
    def __init__(self):
        self.samples={k:deque(maxlen=18000) for k in ('keyboard','camera','scan')}
        self.mode=None; self.since=0; self.last=None
    def frame(self,mode,now=None):
        now=time.perf_counter() if now is None else now
        if mode!=self.mode:
            self.mode=mode; self.since=now; self.last=now; return
        if mode in self.samples and self.last is not None and now-self.since>=2 and now>self.last:
            self.samples[mode].append((now-self.last)*1000)
        self.last=now
    def summary(self):
        out={}
        for k,values in self.samples.items():
            n=len(values)
            if not n: out[k]={'frames':0,'status':'INSUFFICIENT DATA'}; continue
            total=sum(values); ordered=sorted(values)
            out[k]=dict(frames=n,seconds=round(total/1000,2),average_fps=round(n*1000/total,2),p95_ms=round(ordered[math.ceil(n*.95)-1],2),status='OK' if total>=25000 else 'SHORT SAMPLE')
        return out
    def save(self): return write_json(DATA/'fps_report.json',self.summary())
