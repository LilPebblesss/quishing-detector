import { View } from 'react-native';
import { theme } from '../../lib/styles';

export function QrLogo({
  size = 30,
  color = theme.text,
  accent = theme.accent,
}: {
  size?: number;
  color?: string;
  accent?: string;
}) {
  const cell = size / 5;
  const finderPositions = [
    [0, 0],
    [3, 0],
    [0, 3],
  ];

  return (
    <View style={{ width: size, height: size }}>
      {finderPositions.map(([x, y]) => (
        <View
          key={`${x}-${y}`}
          style={{
            position: 'absolute',
            left: x * cell,
            top: y * cell,
            width: cell * 2 - 2,
            height: cell * 2 - 2,
            borderWidth: 1.5,
            borderColor: color,
          }}
        >
          <View
            style={{
              position: 'absolute',
              left: cell * 0.42,
              top: cell * 0.42,
              width: cell * 0.9,
              height: cell * 0.9,
              backgroundColor: color,
            }}
          />
        </View>
      ))}
      <View
        style={{
          position: 'absolute',
          left: 2 * cell,
          top: 2 * cell,
          width: cell - 2,
          height: cell - 2,
          backgroundColor: accent,
        }}
      />
    </View>
  );
}

export default QrLogo;
