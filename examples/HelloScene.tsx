import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, spring, Easing} from 'remotion';

/**
 * The whole idea in one file: animation is a *function of the frame number*.
 * No CSS transitions/animations — those don't render. Drive every value with
 * useCurrentFrame() + interpolate() (or spring()).
 *
 * Add to src/Root.tsx:
 *   <Composition id="Hello" component={HelloScene}
 *     durationInFrames={120} fps={30} width={1920} height={1080} />
 */
export const HelloScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  // fade + rise in over the first second, with an ease-out curve
  const enter = interpolate(frame, [0, fps], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });

  // a springy accent that pops slightly later
  const pop = spring({frame: frame - fps * 0.5, fps, config: {damping: 12, stiffness: 120}});

  return (
    <AbsoluteFill
      style={{
        background: '#0a0e13',
        color: '#e7edf3',
        fontFamily: 'monospace',
        alignItems: 'center',
        justifyContent: 'center',
        flexDirection: 'column',
        gap: 24,
      }}
    >
      <div style={{fontSize: 92, fontWeight: 800, opacity: enter, transform: `translateY(${(1 - enter) * 30}px)`}}>
        hello, <span style={{color: '#b6f24e'}}>code-to-video</span>
      </div>
      <div style={{fontSize: 30, color: '#5ad1e6', opacity: pop, transform: `scale(${interpolate(pop, [0, 1], [0.7, 1])})`}}>
        animation = f(frame)
      </div>
    </AbsoluteFill>
  );
};
