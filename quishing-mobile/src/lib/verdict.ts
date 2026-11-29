import { theme } from './theme';

export function verdictBorderColor(verdict: string): string {
  if (verdict === 'malicious') return theme.danger;
  if (verdict === 'suspicious') return theme.amber;
  return theme.safe;
}

export function verdictBackgroundColor(verdict: string): string {
  if (verdict === 'malicious') return theme.dangerSoft;
  if (verdict === 'suspicious') return theme.amberSoft;
  return theme.safeSoft;
}

export function verdictBarColor(verdict: string): string {
  if (verdict === 'malicious') return theme.danger;
  if (verdict === 'suspicious') return theme.amber;
  return theme.safe;
}

export function verdictTextColor(verdict: string): string {
  if (verdict === 'malicious') return theme.danger;
  if (verdict === 'suspicious') return theme.amber;
  return theme.safe;
}

export function verdictLabel(verdict: string): string {
  if (verdict === 'malicious') return 'Malicious';
  if (verdict === 'suspicious') return 'Suspicious';
  return 'Low risk';
}
