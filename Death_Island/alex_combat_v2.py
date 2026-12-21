"""Visual-only combat revision. Keep the original attack hook and state machine."""
from alex_combat import AlexCombat as PreviousCombat

CLIPS = {'attack': (16,48,False), 'sword_attack': (15,60,False)}


def load_combat_clips(animator):
    for state,(count,fps,loop) in CLIPS.items():
        animator.load_sheet(state,'v2_'+state+'.png',count,fps,loop=loop)
    # These are visual variants, not states. They use the exact same frame index.
    for state in ('idle','walk','run','dash','sword_attack'):
        clip=animator.clips[state]
        animator.load_sheet('armed_'+state,'v2_armed_'+state+'.png',clip.count,clip.fps,loop=clip.loop)


class AlexCombat(PreviousCombat):
    def has_armed_frame(self,animator):
        return bool(animator is not None and 'armed_'+str(animator.state) in animator.clips)

    def uses_baked_weapon(self,animator):
        return bool(animator is not None and "armed_idle" in animator.clips)

    def draw_character(self,screen,animator,center,sword):
        if sword and self.has_armed_frame(animator):
            frame=animator.clips['armed_'+animator.state].frames[animator.direction][animator.frame_index]
            return screen.blit(frame,frame.get_rect(center=(round(center[0]),round(center[1]))))
        return animator.draw(screen,center)

    def sword_pose(self,animator):
        # Old renderer used only if assets could not load; never use obsolete anchors.
        return None
