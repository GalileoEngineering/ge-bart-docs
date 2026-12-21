"""Generate documentation screenshots of BART with simulated data (no hardware).
Usage: python make_screenshots.py <path to GE_PyChrono project> <output folder>
Uses the Qt offscreen platform. Nothing is sent to any device."""
import sys, os, random, traceback
os.environ["QT_QPA_PLATFORM"] = "offscreen"
if sys.platform == "win32":
    os.environ.setdefault("QT_QPA_FONTDIR", r"C:\Windows\Fonts")   # offscreen needs a font folder on Windows
proj, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
os.chdir(out)                       # logs/config created here, not in the project
sys.path.insert(0, proj)
from PySide6.QtWidgets import QApplication, QCheckBox, QMenu
from PySide6.QtCore import QPoint
from PIL import Image
sys.argv = ["x"]
import src.main as m
# Use a clean configuration: never read or write the real logs/config of the project
import src.gui.settings_tab as _stm
_stm.LOG_DIR = out; _stm.CONFIG_FILE = os.path.join(out, "config.json"); _stm.CUSTOM_AUDIO_DIR = os.path.join(out, "custom_audio")
try:
    import src.gui.terminal_tab as _ttm
    for _n in ("LOG_DIR", "LOGS_DIR"):
        if hasattr(_ttm, _n): setattr(_ttm, _n, out)
except Exception: pass
app = QApplication(sys.argv); app.setStyle("Fusion"); app.setPalette(m.build_dark_palette())
from src.gui.main_window import MainWindow
from src.gui.bt_dialog import BluetoothDialog
O = out + os.sep
def P(): app.processEvents()
def grab(widget, name): P(); widget.grab().save(O + name)
def safe(label, fn):
    try: fn()
    except Exception: print("FAILED", label); traceback.print_exc()
w = MainWindow(); w.resize(1400, 850); w.show(); P()
def idx(n):
    for i in range(w.tabs.count()):
        if w.tabs.tabText(i).startswith(n): return i
rt, st, cf = w.race_tab, w.settings_tab, w.configuration_tab
random.seed(5)

safe("start", lambda: (w.tabs.setCurrentIndex(idx("Race")), grab(w, "01-start.png")))
def menu():
    mn = QMenu(w); mn.addAction(w.action_connect); mn.addAction(w.action_disconnect)
    mn.popup(w.mapToGlobal(QPoint(12, 34))); P()
    mn.grab().save(O + "_menu.png"); mn.hide()
safe("menu", menu)
def scan(filt, title, header, f_all, f_filtered, devs):
    d = BluetoothDialog(w, device_filter=filt, dialog_title=title, header_title=header, filter_label="Show all BLE devices")
    d.resize(520, 600); d.show(); P()
    d._stop_thread_safe(); d._closing = False; P()
    for n, a, r in devs: d.on_device_found(n, a, r)
    d.spinner.stop(); d.btn_scan.setEnabled(True); d.btn_scan.setText("Scan Again"); d.on_scan_finished(); P()
    d.grab().save(O + f_filtered)
    d.filter_checkbox.setChecked(True); P(); d.grab().save(O + f_all)
    d._closing = True; d.hide()
devs = [("BART_MASTER","AA:BB:CC:00:00:01",-48),("BART_SLAVE1","AA:BB:CC:00:00:02",-63),("JBL Flip 5","AA:BB:CC:00:00:03",-71),("Galaxy Watch","AA:BB:CC:00:00:04",-80),("CONFIG_MODE","AA:BB:CC:00:00:05",-55)]
safe("scan", lambda: scan(lambda n: bool(n) and (n.startswith("BART_") or n in {"BART_CONFIG","CONFIG_MODE"}), "Device Scanner", "Connect Device", "03b-scan-all.png", "03a-scan.png", devs))
def connecting():
    w.bt_name = "BART_MASTER"; w._connecting_label.setText("Connecting to BART_MASTER\u2026")
    w.connecting_overlay.setGeometry(w.rect()); w.connecting_overlay.show(); w.connecting_overlay.raise_()
    grab(w, "04-connecting.png"); w.connecting_overlay.hide()
safe("connecting", connecting)
def connected():
    w.race_tab_overlay.hide(); w.config_tab_overlay.hide()
    w._set_connection_status_text("Connected: BART_MASTER"); w._apply_device_presence_mask(0b0011)
    grab(w, "05-connected.png")
safe("connected", connected)
def menu_composite():
    base = Image.open(O + "05-connected.png").convert("RGB").crop((0, 0, 720, 130))
    mn = Image.open(O + "_menu.png").convert("RGB"); base.paste(mn, (12, 34))
    base.resize((base.width*2, base.height*2), Image.LANCZOS).save(O + "02-menu.png")
safe("menu composite", menu_composite)
def settings():
    w.tabs.setCurrentIndex(idx("Settings")); w.resize(1400, 1900); P(); st.radio_time.setChecked(True)
    for g, n in [(st.race_group,"race"),(st.lane_group,"lanes"),(st.opts_group,"rules"),(st.sound_group,"sounds"),(st.app_group,"appearance")]:
        grab(g, f"06-settings-{n}.png")
    st.radio_laps.setChecked(True); P(); grab(st.race_group, "06-settings-race-laps.png"); st.radio_time.setChecked(True)
    grab(st.btn_apply, "06-settings-apply.png")
    fs = [c for c in st.findChildren(QCheckBox) if c.text().lower().startswith("false start")]
    if fs:
        fs[0].setChecked(True); P(); grab(st.opts_group, "06-settings-rules-fs.png"); fs[0].setChecked(False); P()
    else: print("False start checkbox not found")
    w.resize(1400, 850); P()
safe("settings", settings)
def race():
    w.tabs.setCurrentIndex(idx("Race"))
    rt.clear_race(); rt._set_status("STOPPED"); grab(w, "07a-race-ready.png")
    btn = rt.btn_start; rt.current_state = "RUNNING"
    btn.setText("2"); btn.setStyleSheet("QPushButton{background-color:#ff3333;color:white;border:2px solid #ff0000;font-size:24px;font-weight:bold;border-radius:10px;}"); btn.setEnabled(False)
    grab(w, "07b-race-countdown.png"); btn.setText("START"); btn.setStyleSheet("")
    if hasattr(rt, "begin_race"): rt.begin_race()
    cs = 0
    for lap in range(1, 6):
        for lane in range(1, 5):
            t = random.uniform(4.8, 5.6) + lane*0.05; cs += int(t*100/4)
            rt.update_lap({"lane": lane, "lap_number": lap, "lap_time": t, "race_time_cs": cs})
    rt.current_state = "RUNNING"; rt._set_status("RUNNING"); grab(w, "07c-race-running.png")
    rt.current_state = "PAUSED"; rt._set_status("PAUSED"); btn.setText("RESUME"); grab(w, "07d-race-paused.png"); btn.setText("START")
    rt.current_state = "STOPPED"; rt._set_status("STOPPED"); grab(w, "07e-race-stopped.png")
    rt.clear_race(); rt.race_mode = "laps"; rt.lap_limit = 5
    rt.set_lap_finish_configuration("all", range(1, 5)); rt._refresh_header(); cs = 0
    for lap in range(1, 6):
        for lane in range(1, 5):
            t = random.uniform(4.8, 5.6) + lane*0.08; cs += int(t*100/4)
            rt.update_lap({"lane": lane, "lap_number": lap, "lap_time": t, "race_time_cs": cs})
    rt.current_state = "STOPPED"; rt._set_status("STOPPED"); grab(w, "07f-race-laps-finished.png")
safe("race", race)
def config():
    w.tabs.setCurrentIndex(idx("Configuration")); grab(w, "08a-config-start.png")
    scan(lambda n: n in {"BART_CONFIG","CONFIG_MODE"}, "Configuration Scanner", "Connect Configuration Device", "08c-config-scan-all.png", "08b-config-scan.png", devs)
safe("config", config)
def terminal():
    tt = w.terminal_tab
    for hx, mean in [("A5 01 01 00 00 01 00 E3 14 00 7A 01 00 5C","LAP lane 1"),("A5 01 01 00 01 01 00 FC 14 00 8B 01 00 31","LAP lane 2")]: tt.log_ble(hx, "RX", mean)
    tt.log_ble("A5 90 01 6E", "TX", "START"); tt.log_race_command("Start / Resume race")
    for lane, lap, t, b, r in [(1,1,5.091,5.091,5.09),(2,1,4.924,4.924,5.02),(3,1,5.642,5.642,5.64),(1,2,5.040,5.040,10.13)]:
        tt.log_race_lap(lane, lap, t, b, r, lap)
    tt.log_debug("ACK OP=0x01 \u2192 OK", "SUCCESS")
    w.tabs.setCurrentIndex(idx("Terminal")); grab(w, "terminal.png")
safe("terminal", terminal)
for f in ("_menu.png",):
    try: os.remove(O + f)
    except OSError: pass
print("done"); os._exit(0)
