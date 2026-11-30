import { View, Text, TouchableOpacity, Modal, ActivityIndicator, StyleSheet } from 'react-native';
import { theme, fonts, fontSizes, borderWidth, shadowOffset, spacing } from '../../lib/theme';

type Result = any;

export function ResultModal({ visible, loading, result, scannedUrl, onClose }: { visible: boolean; loading: boolean; result: Result; scannedUrl: string; onClose: () => void }) {
  return (
    <Modal visible={visible} transparent animationType="fade">
      <View style={styles.modalOverlay}>
        <View style={styles.modalContent}>
          <Text style={styles.modalTitle}>TARGET_URL</Text>
          <Text style={styles.modalUrl}>{result?.original_url || scannedUrl || '—'}</Text>
          {loading && <View style={styles.loadingRow}><ActivityIndicator size="small" color={theme.brand} /><Text style={styles.loadingText}>ANALYZING...</Text></View>}
          {!loading && result?.error && <Text style={styles.errorText}>{result.error}</Text>}
          {!loading && result && !result.error && result.verdict && (
            <>
              <View style={[styles.verdictBox, { backgroundColor: result.verdict === 'DANGEROUS' ? theme.dangerSoft : theme.safeSoft, borderColor: result.verdict === 'DANGEROUS' ? theme.danger : theme.safe }]}>
                <Text style={[styles.verdictText, { color: result.verdict === 'DANGEROUS' ? theme.danger : theme.safe }]}>{result.verdict === 'DANGEROUS' ? '[ DANGEROUS ]' : '[ SAFE ]'}</Text>
              </View>
              <Text style={styles.scoreText}>Risk Score: {result.heuristics?.score ?? 0}/100</Text>
              {result.virustotal && (
                <View style={styles.vtBox}>
                  <Text style={styles.vtTitle}>VirusTotal Analysis</Text>
                  {result.virustotal.total_engines > 0 ? (
                    <>
                      <Text style={styles.vtLine}>Malicious: {result.virustotal.malicious}</Text>
                      <Text style={styles.vtLine}>Suspicious: {result.virustotal.suspicious}</Text>
                      <Text style={styles.vtLine}>Harmless: {result.virustotal.harmless}</Text>
                      <Text style={styles.vtLine}>Undetected: {result.virustotal.undetected}</Text>
                      <Text style={styles.vtLine}>Total: {result.virustotal.total_engines}</Text>
                    </>
                  ) : (
                    <Text style={styles.vtLine}>{result.virustotal.status || 'VirusTotal unavailable'}</Text>
                  )}
                </View>
              )}
              {result.virustotal && result.virustotal.total_engines === 0 && <Text style={styles.noteText}>LIMITED CHECK - VirusTotal not used.</Text>}
            </>
          )}
          <TouchableOpacity style={styles.closeBtn} onPress={onClose}><Text style={styles.closeBtnText}>[ CLOSE ]</Text></TouchableOpacity>
        </View>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  modalOverlay: { flex: 1, backgroundColor: 'rgba(0,0,0,0.5)', justifyContent: 'center', padding: spacing.lg },
  modalContent: { backgroundColor: theme.surface, borderWidth, borderColor: theme.ink, padding: spacing.lg, shadowColor: theme.brand, shadowOffset: { width: shadowOffset, height: shadowOffset }, shadowOpacity: 1, shadowRadius: 0, elevation: shadowOffset },
  modalTitle: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.brand, marginBottom: spacing.xs },
  modalUrl: { fontFamily: fonts.mono, fontSize: fontSizes.small, color: theme.ink, marginBottom: spacing.md },
  loadingRow: { flexDirection: 'row', alignItems: 'center', gap: spacing.sm, marginBottom: spacing.md },
  loadingText: { fontFamily: fonts.mono, color: theme.muted },
  errorText: { fontFamily: fonts.mono, color: theme.danger, marginBottom: spacing.md },
  verdictBox: { borderWidth, borderColor: theme.ink, padding: spacing.md, marginBottom: spacing.md, backgroundColor: theme.safeSoft },
  verdictText: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.safe, marginBottom: spacing.xs },
  scoreText: { fontFamily: fonts.mono, fontSize: 16, color: theme.ink, marginBottom: spacing.md },
  vtBox: { borderWidth: 2, borderColor: theme.ink, padding: spacing.md, marginBottom: spacing.md },
  vtTitle: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.brand, marginBottom: spacing.xs },
  vtLine: { fontFamily: fonts.mono, fontSize: 16, color: theme.ink },
  noteText: { fontFamily: fonts.mono, fontSize: fontSizes.small, color: theme.muted },
  closeBtn: { backgroundColor: theme.surface, borderWidth, borderColor: theme.ink, padding: spacing.sm },
  closeBtnText: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.ink },
});

export default ResultModal;
