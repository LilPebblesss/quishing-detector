export function toErrorMessage(error: any): string {
  const isTimeout =
    error?.code === 'ECONNABORTED' || (typeof error?.message === 'string' && error.message.includes('timeout'));
  if (isTimeout) {
    const apiUrl = process.env.EXPO_PUBLIC_API_URL || 'LAN';
    return 'Error: server took too long to respond. Make sure backend is running on ' + apiUrl;
  }
  return 'Error: ' + (error?.message || 'request failed');
}
