import numpy as np
from scipy import signal


def bandpass_filter(sig, fs=250, lo=0.5, hi=4.0, order=4):
    nyq  = fs / 2.0
    b, a = signal.butter(order, [lo / nyq, hi / nyq], btype="band")
    return signal.filtfilt(b, a, sig)


def detect_heartbeat_peaks(sig, fs=250, min_distance_s=0.4):
    min_dist = int(min_distance_s * fs)
    peaks, _ = signal.find_peaks(sig, distance=min_dist,
                                  height=sig.mean())
    return peaks


def detect_heartbeat_peaks_weighted(signals, fs=250, min_distance_s=0.4):
    """
    signals: [n_channels, n_samples]
    Weighted average by per-channel std (last 1 s).
    Returns peak indices on the weighted signal.
    """
    n_samples = signals.shape[1]
    window    = min(int(fs), n_samples)
    w_k       = signals[:, -window:].std(axis=1) + 1e-12
    w_k      /= w_k.sum()
    s_avg     = (w_k[:, None] * signals).sum(axis=0)
    filtered  = bandpass_filter(s_avg, fs=fs)
    return detect_heartbeat_peaks(filtered, fs=fs, min_distance_s=min_distance_s)
