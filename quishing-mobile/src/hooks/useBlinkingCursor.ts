import { useEffect, useState } from 'react';
import { AccessibilityInfo } from 'react-native';

const BLINK_INTERVAL_MS = 500;

export function useBlinkingCursor(): boolean {
  const [visible, setVisible] = useState(true);

  useEffect(() => {
    let reduceMotion = false;
    let intervalId: ReturnType<typeof setInterval> | null = null;

    (async () => {
      try {
        reduceMotion = !!(await AccessibilityInfo.isReduceMotionEnabled());
      } catch {
        reduceMotion = false;
      }
      if (reduceMotion) {
        setVisible(true);
        return;
      }
      intervalId = setInterval(() => {
        setVisible((previous) => !previous);
      }, BLINK_INTERVAL_MS);
    })();

    return () => {
      if (intervalId) clearInterval(intervalId);
    };
  }, []);

  return visible;
}
