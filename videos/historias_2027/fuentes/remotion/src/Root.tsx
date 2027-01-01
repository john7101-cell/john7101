import React from 'react';
import {Composition} from 'remotion';
import {Main} from './Main';
export const Root = () => (
  <Composition id="Story" component={Main as any} fps={30} width={720} height={1280} durationInFrames={300}
    defaultProps={{words: [], cards: [], fx: [0, 0], dur: 10, tail: null, confetti: null, src: 'base1.mp4'}}
    calculateMetadata={({props}: any) => ({durationInFrames: Math.round(props.dur * 30)})}/>
);
