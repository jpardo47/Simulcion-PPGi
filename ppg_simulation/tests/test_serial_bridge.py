import time
from mcu.serial_bridge import MCUSerialBridge

def test_simulated_mode_no_crash():
    bridge = MCUSerialBridge(port=None)
    bridge.connect()
    assert not bridge.connected
    assert bridge.simulated

def test_simulated_data_generated():
    bridge = MCUSerialBridge(port=None)
    bridge.connect()
    bridge.start_reading()
    time.sleep(0.1)
    samples = bridge.get_latest(10)
    bridge.stop()
    assert len(samples) > 0

def test_simulated_data_format():
    bridge = MCUSerialBridge(port=None)
    bridge.connect()
    bridge.start_reading()
    time.sleep(0.1)
    samples = bridge.get_latest(5)
    bridge.stop()
    for adc660, adc940 in samples:
        assert 0 <= adc660 <= 4095
        assert 0 <= adc940 <= 4095

def test_parse_csv_line():
    bridge = MCUSerialBridge(port=None)
    result = bridge._parse_line("2048,1500\n")
    assert result == (2048, 1500)

def test_parse_invalid_line_returns_none():
    bridge = MCUSerialBridge(port=None)
    assert bridge._parse_line("bad data") is None
    assert bridge._parse_line("") is None
