export type AnalysisResult = {
  original_url?: string;
  url?: string;
  verdict?: string;
  heuristics?: { score?: number; triggered_features?: string[] };
  redirect?: { hop_count?: number };
  virustotal?: {
    total_engines?: number;
    malicious?: number;
    suspicious?: number;
    harmless?: number;
    undetected?: number;
    is_flagged?: boolean;
    note?: string;
  };
  error?: string;
};
