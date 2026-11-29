import { Text } from 'react-native';
import { theme, fonts, fontSizes } from '../../lib/theme';

export function PixelLabel({ children }: { children: React.ReactNode }) {
  return <Text style={{ fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.muted }}>{children}</Text>;
}

export default PixelLabel;
