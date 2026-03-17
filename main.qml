import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

ApplicationWindow {
    visible: true
    width: 450
    height: 550
    title: "网络延迟测量工具 (TCP/UDP)"
    color: "#f4f4f9"

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 15

        // ===== 顶部设置区域 =====
        GroupBox {
            title: "网络设置"
            Layout.fillWidth: true
            font.bold: true

            GridLayout {
                columns: 2
                anchors.fill: parent
                rowSpacing: 10
                columnSpacing: 10

                Label { text: "运行模式:" }
                ComboBox {
                    id: modeCombo
                    model: ["Server", "Client"]
                    Layout.fillWidth: true
                    enabled: !backend.isRunning
                }

                Label { text: "协    议:" }
                ComboBox {
                    id: protocolCombo
                    model: ["TCP", "UDP"]
                    Layout.fillWidth: true
                    enabled: !backend.isRunning
                }

                Label { text: "IP  地址:" }
                TextField {
                    id: ipInput
                    text: modeCombo.currentText === "Server" ? "0.0.0.0" : "127.0.0.1"
                    Layout.fillWidth: true
                    enabled: !backend.isRunning
                }

                Label { text: "端    口:" }
                TextField {
                    id: portInput
                    text: "9999"
                    Layout.fillWidth: true
                    enabled: !backend.isRunning
                }
            }
        }

        // ===== 启动/停止按钮 =====
        Button {
            text: backend.isRunning ? "停止测速" : "开始测速"
            Layout.fillWidth: true
            Layout.preferredHeight: 45
            font.pixelSize: 16
            font.bold: true
            
            // 简单的颜色变化
            background: Rectangle {
                color: backend.isRunning ? "#e74c3c" : "#2ecc71"
                radius: 5
            }
            contentItem: Text {
                text: parent.text
                color: "white"
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
                font: parent.font
            }

            onClicked: {
                backend.toggle_test(modeCombo.currentText, protocolCombo.currentText, ipInput.text, portInput.text)
            }
        }

        // ===== 延迟显示区域 =====
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 100
            color: "#ffffff"
            radius: 8
            border.color: "#dcdde1"

            ColumnLayout {
                anchors.centerIn: parent
                Label {
                    text: modeCombo.currentText === "Server" ? "等待客户端..." : "当前延迟 (RTT)"
                    color: "#7f8c8d"
                    font.pixelSize: 14
                    Layout.alignment: Qt.AlignHCenter
                }
                Label {
                    text: modeCombo.currentText === "Server" ? "Echo Mode" : backend.latency
                    color: backend.latency === "Timeout" ? "#e74c3c" : "#2980b9"
                    font.pixelSize: 32
                    font.bold: true
                    Layout.alignment: Qt.AlignHCenter
                }
            }
        }

        // ===== 日志输出区域 =====
        GroupBox {
            title: "运行日志"
            Layout.fillWidth: true
            Layout.fillHeight: true

            ScrollView {
                anchors.fill: parent
                TextArea {
                    text: backend.logs
                    readOnly: true
                    wrapMode: Text.Wrap
                    font.pixelSize: 12
                    color: "#2c3e50"
                    
                    // 自动滚动到最底部
                    onTextChanged: {
                        cursorPosition = length
                    }
                }
            }
        }
    }
}