import { StyleSheet, View, useWindowDimensions } from 'react-native';
import Svg, { Defs, Filter, FeGaussianBlur, Path } from 'react-native-svg';
import { theme } from '../../lib/styles';

const PATH_TOP_RIGHT =
  'M300,220 C350,200 470,290 440,360 C400,420 320,420 300,420 C240,410 200,360 220,310 C245,265 270,225 300,220 Z';
const PATH_BOTTOM_LEFT =
  'M120,300 C135,275 170,260 220,275 C260,288 275,330 245,350 C215,370 155,370 120,350 C90,325 100,300 120,300 Z';

const inertStyle = { pointerEvents: 'none' } as const;

export function BackgroundBlobs() {
  const { width, height } = useWindowDimensions();
  const topRightSize = width * 0.86;
  const bottomLeftSize = width * 0.52;

  return (
    <View style={[StyleSheet.absoluteFill, inertStyle]} pointerEvents="none">
      <Svg
        width={topRightSize}
        height={topRightSize}
        viewBox="0 0 500 500"
        style={{
          position: 'absolute',
          top: height * 0.10,
          left: width - topRightSize * 0.6,
        }}
      >
        <Defs>
          <Filter id="blur-top" x="-50%" y="-50%" width="200%" height="200%">
            <FeGaussianBlur stdDeviation="28" />
          </Filter>
        </Defs>
        <Path d={PATH_TOP_RIGHT} fill="#F5D5DE" fillOpacity={0.4} filter="url(#blur-top)" />
      </Svg>

      <Svg
        width={bottomLeftSize}
        height={bottomLeftSize}
        viewBox="0 0 500 500"
        style={{
          position: 'absolute',
          left: -bottomLeftSize * 0.5,
          top: height - bottomLeftSize * 0.5,
        }}
      >
        <Defs>
          <Filter id="blur-bottom" x="-50%" y="-50%" width="200%" height="200%">
            <FeGaussianBlur stdDeviation="26" />
          </Filter>
        </Defs>
        <Path d={PATH_BOTTOM_LEFT} fill="#F8E0E7" fillOpacity={0.3} filter="url(#blur-bottom)" />
      </Svg>
    </View>
  );
}

export default BackgroundBlobs;
