import { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, Alert, StyleSheet, ActivityIndicator, Platform } from 'react-native';
import { CameraView, useCameraPermissions } from 'expo-camera';
import * as ImagePicker from 'expo-image-picker';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { analyzeUrl, analyzeQrImage } from '../../lib/api';
import { theme, fonts, fontSizes, borderWidth, shadowOffset, spacing } from '../../lib/theme';
import { Arrow } from '../Arrow';
import { QrLogo } from '../QrLogo';
import { ScanFrame } from '../ScanFrame';
import { ResultModal } from '../ResultModal';

export default function HomeScreen() {
  const insets = useSafeAreaInsets();
  const [permission, requestPermission] = useCameraPermissions();
  const [scanning, setScanning] = useState(false);
  const [loading, setLoading] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [scannedUrl, setScannedUrl] = useState('');
  const [result, setResult] = useState<any>(null);
  const [urlInput, setUrlInput] = useState('');

  const runAnalysis = async (url: string) => {
    setScannedUrl(url);
    setShowModal(true);
    setLoading(true);
    setResult(null);
    try {
      const res = await analyzeUrl(url);
      setResult(res);
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      setResult({ error: detail ? 'Please enter a valid URL' : 'Error: ' + (err?.code === 'ECONNABORTED' || err?.message?.includes('timeout') ? 'server took too long' : err.message || 'request failed') });
    }
    setLoading(false);
  };

  const handleManual = () => {
    if (!urlInput.trim()) return;
    runAnalysis(urlInput.trim());
  };

  const handlePickImage = async () => {
    const perm = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!perm.granted) { Alert.alert('Gallery permission is required'); return; }
    const picked = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 1 });
    if (picked.canceled) return;
    setShowModal(true);
    setLoading(true);
    setResult(null);
    try {
      const res = await analyzeQrImage(picked.assets[0].uri);
      if (res.error) setResult({ error: res.error });
      else { setScannedUrl(res.original_url || res.url || ''); setResult(res); }
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      setResult({ error: detail ? 'Please enter a valid URL' : 'Error: ' + (err?.message || 'upload failed') });
    }
    setLoading(false);
  };

  const closeModal = () => { setShowModal(false); setScannedUrl(''); setResult(null); setUrlInput(''); };

  if (scanning) {
    if (!permission?.granted) {
      return (
        <View style={styles.center}>
          <Text style={styles.permText}>Camera permission is required to scan QR codes.</Text>
          <TouchableOpacity style={styles.permBtn} onPress={requestPermission}>
            <Text style={styles.permBtnText}>[ ALLOW CAMERA ]</Text>
          </TouchableOpacity>
        </View>
      );
    }
    return (
      <View style={styles.cameraScreen}>
        <CameraView style={StyleSheet.absoluteFill} facing="back" barcodeScannerSettings={{ barcodeTypes: ['qr'] }} onBarcodeScanned={({ data }) => { if (loading || showModal) return; setScanning(false); runAnalysis(data); }} />
        <View style={styles.cameraOverlay}>
          <View style={styles.cameraFrame}><ScanFrame /></View>
          <View style={styles.cameraBottom}>
            <Text style={styles.cameraHint}>POINT AT A QR CODE</Text>
            <TouchableOpacity style={styles.closeBtn} onPress={() => setScanning(false)}>
              <Text style={styles.closeBtnText}>[ CLOSE ]</Text>
            </TouchableOpacity>
    </View>
        </View>
      </View>
    );
  }

  return (
    <View style={[styles.screen, Platform.OS === 'web' ? { height: '100svh' as any } : {}]}>
      <Text style={styles.title}>QUISHING DETECTOR</Text>
      <TouchableOpacity style={styles.frameWrap} onPress={() => { if (!permission?.granted) requestPermission(); setScanning(true); }}>
        <ScanFrame />
        <View style={styles.frameCenter}>
          <QrLogo size={48} color={theme.muted} accent={theme.muted} />
          <Text style={styles.frameLabel}>TAP TO SCAN</Text>
        </View>
      </TouchableOpacity>
      <TouchableOpacity style={styles.primaryBtn} onPress={() => { if (!permission?.granted) requestPermission(); setScanning(true); }}>
        <Text style={styles.primaryBtnText}>[ INITIATE SCAN ]</Text>
      </TouchableOpacity>
      <TouchableOpacity style={styles.secondaryBtn} onPress={handlePickImage}>
        <Text style={styles.secondaryBtnText}>[ CHOOSE IMAGE ]</Text>
      </TouchableOpacity>
      <View style={[styles.urlBlock, { marginBottom: Platform.OS === 'web' ? 80 : 0 }]}>
        <Text style={styles.urlLabel}>{'> '}OR PASTE URL</Text>
        <View style={styles.inputRow}>
          <TextInput style={styles.input} placeholder="https://" placeholderTextColor={theme.muted} value={urlInput} onChangeText={setUrlInput} autoCapitalize="none" autoCorrect={false} returnKeyType="go" onSubmitEditing={handleManual} />
          <TouchableOpacity style={styles.arrowBtn} onPress={handleManual}><Arrow size={18} color={theme.textOnDark} /></TouchableOpacity>
        </View>
      </View>
      {loading && <ActivityIndicator size="small" color={theme.brand} />}
      <ResultModal visible={showModal} loading={loading} result={result} scannedUrl={scannedUrl} onClose={closeModal} />
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: theme.bg, padding: spacing.lg, overflow: 'hidden', height: '100%' as any },
  brandRow: { flexDirection: 'row', alignItems: 'center', gap: spacing.sm, marginBottom: spacing.md },
  brandText: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.brand },
  title: { fontFamily: fonts.pixel, fontSize: fontSizes.title, color: theme.brand, lineHeight: 26, marginBottom: spacing.lg, marginTop: 32 },
  frameWrap: { width: '100%', aspectRatio: 1, maxHeight: 300, alignSelf: 'center', marginBottom: 64 },
  frameCenter: { ...StyleSheet.absoluteFill, alignItems: 'center', justifyContent: 'center', gap: spacing.sm },
  frameLabel: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.muted },
  primaryBtn: { backgroundColor: theme.brand, borderWidth, borderColor: theme.ink, padding: spacing.md, marginBottom: spacing.lg, shadowColor: theme.ink, shadowOffset: { width: shadowOffset, height: shadowOffset }, shadowOpacity: 1, shadowRadius: 0, elevation: shadowOffset },
  primaryBtnText: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.textOnDark, textAlign: 'center' },
  secondaryBtn: { backgroundColor: theme.surface, borderWidth, borderColor: theme.ink, padding: spacing.md, marginBottom: spacing.lg, shadowColor: theme.brand, shadowOffset: { width: shadowOffset, height: shadowOffset }, shadowOpacity: 1, shadowRadius: 0, elevation: shadowOffset },
  secondaryBtnText: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.ink, textAlign: 'center' },
  urlLabel: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.brand, marginBottom: spacing.xs },
  urlBlock: { borderWidth, borderColor: theme.ink, backgroundColor: theme.surface, padding: spacing.sm },
  inputRow: { flexDirection: 'row', alignItems: 'center', gap: spacing.sm },
  input: { flex: 1, fontFamily: fonts.mono, fontSize: fontSizes.body, color: theme.ink, padding: spacing.sm, borderWidth: 1, borderColor: theme.muted },
  arrowBtn: { backgroundColor: theme.brand, borderWidth, borderColor: theme.ink, width: 36, height: 36, alignItems: 'center', justifyContent: 'center' },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: theme.bg },
  permText: { fontFamily: fonts.mono, color: theme.ink, textAlign: 'center', marginBottom: spacing.md },
  permBtn: { backgroundColor: theme.brand, borderWidth, borderColor: theme.ink, padding: spacing.md },
  permBtnText: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.textOnDark },
  cameraScreen: { flex: 1, backgroundColor: '#000' },
  cameraOverlay: { flex: 1, justifyContent: 'center', alignItems: 'center', gap: spacing.lg, padding: spacing.lg },
  cameraFrame: { width: '78%', aspectRatio: 1, alignSelf: 'center', borderWidth, borderColor: theme.brand },
  cameraBottom: { alignItems: 'center', gap: spacing.md },
  cameraHint: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.textOnDark, backgroundColor: 'rgba(0,0,0,0.6)', padding: spacing.sm },
  closeBtn: { backgroundColor: theme.surface, borderWidth, borderColor: theme.ink, padding: spacing.sm },
  closeBtnText: { fontFamily: fonts.pixel, fontSize: fontSizes.label, color: theme.ink },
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
});
