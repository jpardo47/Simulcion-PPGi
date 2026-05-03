import numpy as np
from utils.signal_processing import bandpass_filter, detect_heartbeat_peaks

_FS = 250

def _make_ppg(hr_bpm=75, n_sec=5, fs=_FS):
    rng = np.random.default_rng(42)
    t  = np.arange(n_sec * fs) / fs
    T  = 60.0 / hr_bpm
    A  = (np.exp(-50 * (t % T - 0.2*T)**2) +
          0.15 * np.exp(-200 * (t % T - 0.5*T)**2))
    return t, 500.0 + 10.0 * A + rng.standard_normal(len(t)) * 0.5

def test_bandpass_attenuates_dc():
    t, sig = _make_ppg()
    filtered = bandpass_filter(sig, fs=_FS)
    assert filtered.std() < sig.std()
    assert abs(filtered.mean()) < 1.0   # DC removed

def test_bandpass_preserves_cardiac():
    t, sig = _make_ppg(hr_bpm=75)
    filtered = bandpass_filter(sig, fs=_FS)
    freqs = np.fft.rfftfreq(len(filtered), 1/_FS)
    power = np.abs(np.fft.rfft(filtered))**2
    peak_freq = freqs[np.argmax(power)]
    assert abs(peak_freq - 75/60) < 0.2

def test_detect_peaks_returns_array():
    t, sig = _make_ppg(hr_bpm=75, n_sec=10)
    filtered = bandpass_filter(sig, fs=_FS)
    peaks = detect_heartbeat_peaks(filtered, fs=_FS)
    assert len(peaks) > 0

def test_detect_peaks_correct_rate():
    t, sig = _make_ppg(hr_bpm=75, n_sec=10)
    filtered = bandpass_filter(sig, fs=_FS)
    peaks = detect_heartbeat_peaks(filtered, fs=_FS)
    assert 8 <= len(peaks) <= 16

def test_weighted_peak_detection():
    from utils.signal_processing import detect_heartbeat_peaks_weighted
    n = 10 * _FS
    signals = np.zeros((16, n))
    t = np.arange(n) / _FS
    T = 60.0 / 75
    for ch in range(16):
        amp = 5.0 + ch * 0.5
        signals[ch] = amp * np.sin(2 * np.pi / T * t)
    peaks = detect_heartbeat_peaks_weighted(signals, fs=_FS)
    assert len(peaks) >= 5
