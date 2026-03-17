import sys
import socket
import time
from PySide6.QtCore import QObject, Signal, Slot, Property, QThread
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

class NetworkThread(QThread):
    log_msg = Signal(str)
    latency_update = Signal(str)

    def __init__(self, mode, protocol, ip, port):
        super().__init__()
        self.mode = mode          # "Server" 或 "Client"
        self.protocol = protocol  # "TCP" 或 "UDP"
        self.ip = ip
        self.port = int(port)
        self.is_running = True

    def run(self):
        try:
            if self.mode == "Server":
                if self.protocol == "TCP":
                    self.run_tcp_server()
                else:
                    self.run_udp_server()
            else:
                if self.protocol == "TCP":
                    self.run_tcp_client()
                else:
                    self.run_udp_client()
        except Exception as e:
            self.log_msg.emit(f"错误: {str(e)}")
            self.latency_update.emit("Error")

    def stop(self):
        self.is_running = False

    # ================= 服务端代码 =================
    def run_tcp_server(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind((self.ip, self.port))
            s.listen()
            s.settimeout(1.0) # 防止阻塞无法退出线程
            self.log_msg.emit(f"TCP 服务端启动，监听 {self.ip}:{self.port}...")
            
            while self.is_running:
                try:
                    conn, addr = s.accept()
                    with conn:
                        self.log_msg.emit(f"客户端已连接: {addr}")
                        conn.settimeout(1.0)
                        while self.is_running:
                            try:
                                data = conn.recv(1024)
                                if not data:
                                    break
                                conn.sendall(data) # Echo 模式，原样返回
                            except socket.timeout:
                                continue
                except socket.timeout:
                    continue
        self.log_msg.emit("TCP 服务端已停止。")

    def run_udp_server(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.bind((self.ip, self.port))
            s.settimeout(1.0)
            self.log_msg.emit(f"UDP 服务端启动，监听 {self.ip}:{self.port}...")
            
            while self.is_running:
                try:
                    data, addr = s.recvfrom(1024)
                    s.sendto(data, addr) # Echo
                except socket.timeout:
                    continue
        self.log_msg.emit("UDP 服务端已停止。")

    # ================= 客户端代码 =================
    def run_tcp_client(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(2.0)
            self.log_msg.emit(f"正在连接 TCP 服务端 {self.ip}:{self.port}...")
            s.connect((self.ip, self.port))
            self.log_msg.emit("连接成功，开始测速...")
            
            while self.is_running:
                try:
                    start_time = time.perf_counter()
                    s.sendall(b"ping")
                    data = s.recv(1024)
                    if not data:
                        break
                    rtt = (time.perf_counter() - start_time) * 1000 # 转换为毫秒
                    self.latency_update.emit(f"{rtt:.2f} ms")
                except socket.timeout:
                    self.latency_update.emit("Timeout")
                time.sleep(1) # 每秒发送一次
        self.log_msg.emit("TCP 客户端已停止。")

    def run_udp_client(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(2.0)
            self.log_msg.emit(f"开始向 UDP 服务端 {self.ip}:{self.port} 测速...")
            
            while self.is_running:
                try:
                    start_time = time.perf_counter()
                    s.sendto(b"ping", (self.ip, self.port))
                    data, _ = s.recvfrom(1024)
                    rtt = (time.perf_counter() - start_time) * 1000
                    self.latency_update.emit(f"{rtt:.2f} ms")
                except socket.timeout:
                    self.latency_update.emit("Timeout")
                time.sleep(1)
        self.log_msg.emit("UDP 客户端已停止。")


class LatencyBackend(QObject):
    logChanged = Signal()
    latencyChanged = Signal()
    isRunningChanged = Signal()

    def __init__(self):
        super().__init__()
        self._logs = "准备就绪...\n"
        self._latency = "0.00 ms"
        self._is_running = False
        self.thread = None

    @Property(str, notify=logChanged)
    def logs(self):
        return self._logs

    @Property(str, notify=latencyChanged)
    def latency(self):
        return self._latency

    @Property(bool, notify=isRunningChanged)
    def isRunning(self):
        return self._is_running

    def append_log(self, msg):
        self._logs += msg + "\n"
        self.logChanged.emit()

    @Slot(str)
    def update_latency(self, val):
        self._latency = val
        self.latencyChanged.emit()

    @Slot(str, str, str, str)
    def toggle_test(self, mode, protocol, ip, port):
        if self._is_running:
            # 停止逻辑
            if self.thread:
                self.thread.stop()
                self.thread.wait()
                self.thread = None
            self._is_running = False
            self.isRunningChanged.emit()
            self.append_log("==== 测试已停止 ====")
            self.update_latency("- ms")
        else:
            # 启动逻辑
            self._is_running = True
            self.isRunningChanged.emit()
            self._logs = "" # 清空日志
            self.logChanged.emit()
            self.append_log(f"==== 启动模式: {mode} | {protocol} ====")
            
            self.thread = NetworkThread(mode, protocol, ip, port)
            self.thread.log_msg.connect(self.append_log)
            self.thread.latency_update.connect(self.update_latency)
            self.thread.start()

    @Slot()
    def cleanup(self):
        """程序关闭时调用，安全停止后台网络线程"""
        if self._is_running and self.thread:
            self.thread.stop()
            self.thread.wait() # 等待线程安全退出

if __name__ == "__main__":
    app = QGuiApplication(sys.argv)

    QQuickStyle.setStyle("Fusion")
                         
    engine = QQmlApplicationEngine()
    
    backend = LatencyBackend()
    app.aboutToQuit.connect(backend.cleanup)
    
    engine.rootContext().setContextProperty("backend", backend)
    engine.load("main.qml")
    
    if not engine.rootObjects():
        sys.exit(-1)
    
    # 获取 app 运行的退出状态码
    exit_code = app.exec()
    
    # 手动销毁 QML Engine
    # 强制让 QML 界面在 backend 对象被 Python 回收之前先销毁
    del engine 
    
    # 正常退出程序
    sys.exit(exit_code)