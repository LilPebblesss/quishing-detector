import { useState } from 'react';
import { analyzeUrl, analyzeQrImage } from '../lib/api';
import { toErrorMessage } from '../lib/errorMessages';
import { AnalysisResult } from '../types/analysis';

export function useUrlAnalysis() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [scannedUrl, setScannedUrl] = useState('');

  const runAnalysis = async (url: string) => {
    setScannedUrl(url);
    setLoading(true);
    setResult(null);
    try {
      const response = await analyzeUrl(url);
      setResult(response);
    } catch (error: any) {
      setResult({ error: toErrorMessage(error) });
    }
    setLoading(false);
  };

  const runImageAnalysis = async (imageUri: string) => {
    setLoading(true);
    setResult(null);
    try {
      const response = await analyzeQrImage(imageUri);
      if (response.error) {
        setResult({ error: response.error });
      } else {
        setScannedUrl(response.original_url || response.url || '');
        setResult(response);
      }
    } catch (error: any) {
      setResult({ error: toErrorMessage(error) });
    }
    setLoading(false);
  };

  const reset = () => {
    setScannedUrl('');
    setResult(null);
  };

  return { loading, result, scannedUrl, runAnalysis, runImageAnalysis, reset, setLoading, setResult, setScannedUrl };
}
