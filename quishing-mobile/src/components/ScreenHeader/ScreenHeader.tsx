import { View, Text, TouchableOpacity, useWindowDimensions } from 'react-native';
import React from 'react';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { LinearGradient } from 'expo-linear-gradient';
import { HeaderWave } from '../HeaderWave';
import { theme, headerMetrics, radii, spacing } from '../../lib/theme';

type HeaderButton = {
  iconName?: string;
  element?: React.ReactNode;
  onPress: () => void;
  accessibilityLabel: string;
};

type ScreenHeaderProps = {
  title: string;
  subtitle?: string;
  leftButton?: HeaderButton;
  rightButton?: HeaderButton;
};

export function ScreenHeader({ title, subtitle, leftButton, rightButton }: ScreenHeaderProps) {
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions();

  return (
    <View style={{ width }}>
      <LinearGradient
        colors={[theme.headerStart, theme.headerEnd]}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={{ paddingTop: insets.top + spacing.md, paddingHorizontal: spacing.lg, paddingBottom: headerMetrics.waveHeight }}
      >
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: spacing.lg }}>
          {leftButton ? (
            <TouchableOpacity
              onPress={leftButton.onPress}
              accessibilityLabel={leftButton.accessibilityLabel}
              style={{ width: headerMetrics.buttonSize, height: headerMetrics.buttonSize, borderRadius: headerMetrics.buttonSize / 2, backgroundColor: headerMetrics.buttonBackground, alignItems: 'center', justifyContent: 'center' }}
            >
              {leftButton.element ? leftButton.element : null}
            </TouchableOpacity>
          ) : (
            <View style={{ width: headerMetrics.buttonSize }} />
          )}
          {rightButton ? (
            <TouchableOpacity
              onPress={rightButton.onPress}
              accessibilityLabel={rightButton.accessibilityLabel}
              style={{ width: headerMetrics.buttonSize, height: headerMetrics.buttonSize, borderRadius: headerMetrics.buttonSize / 2, backgroundColor: headerMetrics.buttonBackground, alignItems: 'center', justifyContent: 'center' }}
            >
              {rightButton.element ? rightButton.element : null}
            </TouchableOpacity>
          ) : (
            <View style={{ width: headerMetrics.buttonSize }} />
          )}
        </View>
        <Text style={{ color: theme.textOnDark, fontSize: 26, fontWeight: '700' }}>{title}</Text>
        {subtitle ? <Text style={{ color: theme.textOnDark, opacity: 0.75, fontSize: 14, marginTop: spacing.xs }} numberOfLines={1} ellipsizeMode="tail">{subtitle}</Text> : null}
      </LinearGradient>
      <HeaderWave />
    </View>
  );
}

export default ScreenHeader;
