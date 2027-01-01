import React from 'react';
import {Composition} from 'remotion';
import {Main} from './Main';
export const Root = () => (
  <Composition id="Main" component={Main} durationInFrames={Math.ceil(75.6*30)} fps={30} width={720} height={1280}/>
);
