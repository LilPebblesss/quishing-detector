import { View } from 'react-native';
import { theme } from '../../lib/styles';

export function Arrow({ size = 16, color = theme.accent }: { size?: number; color?: string }) {
  return (
    <View style={{ width: size, height: size, alignItems: 'center', justifyContent: 'center' }}>
      <View style={{ width: size - 2, height: 1.5, backgroundColor: color }} />
      <View
        style={{
          position: 'absolute',
          right: 0,
          width: size * 0.4,
          height: size * 0.4,
          borderTopWidth: 1.5,
          borderRightWidth: 1.5,
          borderColor: color,
          transform: [{ rotate: '45deg' }],
        }}
      />
    </View>
  );
}

export default Arrow;
