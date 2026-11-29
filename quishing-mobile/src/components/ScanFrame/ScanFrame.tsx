import { StyleSheet, View } from 'react-native';
import { theme } from '../../lib/styles';

const frameStyle = {
  flex: 1,
  overflow: 'hidden' as const,
  backgroundColor: 'transparent',
  borderWidth: 1,
  borderColor: theme.accentLine,
};

const inertStyle = { pointerEvents: 'none' } as const;

const bracketBase = {
  position: 'absolute' as const,
  width: '22%',
  height: '22%',
  borderColor: theme.accent,
};

function Brackets() {
  return (
    <>
      <View style={[bracketBase, { top: 0, left: 0, borderTopWidth: 2, borderLeftWidth: 2 }]} />
      <View style={[bracketBase, { top: 0, right: 0, borderTopWidth: 2, borderRightWidth: 2 }]} />
      <View style={[bracketBase, { bottom: 0, left: 0, borderBottomWidth: 2, borderLeftWidth: 2 }]} />
      <View style={[bracketBase, { bottom: 0, right: 0, borderBottomWidth: 2, borderRightWidth: 2 }]} />
    </>
  );
}

export function ScanFrame() {
  return (
    <View style={frameStyle}>
      <Brackets />
    </View>
  );
}

export default ScanFrame;
