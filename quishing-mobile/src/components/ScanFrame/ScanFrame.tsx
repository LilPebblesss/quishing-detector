import { View, StyleSheet } from 'react-native';
import { theme, borderWidth } from '../../lib/theme';

const GRID_STEPS = [1, 2, 3, 4, 5];
const ARM_LENGTH = 36;

export function ScanFrame() {
  return (
    <View style={styles.frame}>
      <View style={styles.grid}>
        {GRID_STEPS.map((step) => (
          <View key={'v' + step} style={[styles.lineVertical, { left: (step / 6) * 100 + '%' as any }]} />
        ))}
        {GRID_STEPS.map((step) => (
          <View key={'h' + step} style={[styles.lineHorizontal, { top: (step / 6) * 100 + '%' as any }]} />
        ))}
      </View>
      <View style={[styles.bracket, styles.topLeft]} />
      <View style={[styles.bracket, styles.topRight]} />
      <View style={[styles.bracket, styles.bottomLeft]} />
      <View style={[styles.bracket, styles.bottomRight]} />
    </View>
  );
}

const styles = StyleSheet.create({
  frame: { flex: 1, backgroundColor: 'transparent', position: 'relative' },
  grid: { ...StyleSheet.absoluteFill },
  lineVertical: { position: 'absolute', backgroundColor: theme.gridStrong, width: 1, height: '100%' },
  lineHorizontal: { position: 'absolute', backgroundColor: theme.gridStrong, width: '100%', height: 1 },
  bracket: { position: 'absolute', width: ARM_LENGTH, height: ARM_LENGTH, borderColor: theme.ink },
  topLeft: { top: 0, left: 0, borderTopWidth: borderWidth, borderLeftWidth: borderWidth },
  topRight: { top: 0, right: 0, borderTopWidth: borderWidth, borderRightWidth: borderWidth },
  bottomLeft: { bottom: 0, left: 0, borderBottomWidth: borderWidth, borderLeftWidth: borderWidth },
  bottomRight: { bottom: 0, right: 0, borderBottomWidth: borderWidth, borderRightWidth: borderWidth },
});

export default ScanFrame;
