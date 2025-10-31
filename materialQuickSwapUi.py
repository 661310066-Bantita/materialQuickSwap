try:
    from PySide6 import QtCore, QtGui, QtWidgets
    from shiboken6 import wrapInstance
except:
    from PySide2 import QtCore, QtGui, QtWidgets
    from shiboken2 import wrapInstance

import maya.OpenMayaUI as omui
import maya.cmds as cmds
import os
import sys
import importlib

script_dir = "C:/Users/pc/Documents/maya/2024/scripts/materialQuickSwap"
if script_dir not in sys.path:
    sys.path.append(script_dir)

import materialQuickSwapUtil as util
importlib.reload(util)

class MaterialQuickSwapPro(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🧱 Material Quick Swap 🎨")
        self.resize(450, 550)
        self.presets = util.loadPresets()

        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(10)

        logo_path = "C:/Users/pc/Documents/maya/2024/scripts/materialQuickSwap/icons/headTitle.png"
        if os.path.exists(logo_path):
            logo_label = QtWidgets.QLabel()
            pixmap = QtGui.QPixmap(logo_path) 
            logo_label.setPixmap(pixmap)
            logo_label.setAlignment(QtCore.Qt.AlignCenter)
            self.main_layout.addWidget(logo_label)

        self.setStyleSheet('''
            QDialog {
                background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                                  stop:0 #167a5f, stop:1 #54a89c);
                border-radius: 10px;
            }
            QLabel {
                font-family: Arial;
                color: #eceae1;
            }
            QLineEdit {
                background-color: #eceae1;
                border: 1.5px solid #2d2d2d;
                border-radius: 6px;
                padding: 3px 6px;
            }
            QPushButton {
                background-color: #eceae1;
                color: #167a5f;
                font-weight: bold;
                border-radius: 10px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #f8de91;
            }
            QPushButton:pressed {
                background-color: #F57F91;
            }
        ''')


        object_layout = QtWidgets.QHBoxLayout()
        self.use_selection_btn = QtWidgets.QPushButton("🎯 Use Current Selection")
        self.object_field = QtWidgets.QLineEdit()
        self.object_field.setPlaceholderText("No object selected")
        self.object_field.setReadOnly(True)
        self.use_selection_btn.clicked.connect(self.getCurrentSelection)

        object_layout.addWidget(self.use_selection_btn)
        object_layout.addWidget(QtWidgets.QLabel("Object:"))
        object_layout.addWidget(self.object_field)
        self.main_layout.addLayout(object_layout)

        library_layout = QtWidgets.QHBoxLayout()
        self.main_layout.addLayout(library_layout)

        preset_layout = QtWidgets.QVBoxLayout()
        library_layout.addLayout(preset_layout)
        preset_layout.addWidget(QtWidgets.QLabel("Preset Library:"))

        self.preset_list = QtWidgets.QListWidget()
        self.preset_list.setIconSize(QtCore.QSize(64, 64))
        self.preset_list.setViewMode(QtWidgets.QListView.IconMode)
        self.preset_list.setResizeMode(QtWidgets.QListView.Adjust)
        self.preset_list.setMovement(QtWidgets.QListView.Static)
        self.preset_list.setSpacing(6)
        preset_layout.addWidget(self.preset_list)
        self.preset_list.setSortingEnabled(False)

        self.loadPresetList()

        preview_layout = QtWidgets.QVBoxLayout()
        library_layout.addLayout(preview_layout)
        preview_layout.addWidget(QtWidgets.QLabel("Preview Sphere (Shader Preview)"))

        self.preview_frame = QtWidgets.QFrame()
        self.preview_frame.setFixedSize(150, 150)
        self.preview_frame.setStyleSheet("background-color: #444; border-radius: 75px;")
        preview_layout.addWidget(self.preview_frame, alignment=QtCore.Qt.AlignCenter)
        preview_layout.addStretch()

        actions_layout = QtWidgets.QHBoxLayout()
        self.main_layout.addLayout(actions_layout)

        self.apply_btn = QtWidgets.QPushButton("Apply")
        self.preview_btn = QtWidgets.QPushButton("Preview")
        self.save_btn = QtWidgets.QPushButton("Save Preset")
        self.load_btn = QtWidgets.QPushButton("Reload Presets")
        self.delete_btn = QtWidgets.QPushButton("Delete Preset")

        for b in [self.apply_btn, self.preview_btn, self.save_btn, self.load_btn, self.delete_btn]:
            actions_layout.addWidget(b)

        self.apply_btn.clicked.connect(self.applyPreset)
        self.preview_btn.clicked.connect(self.previewPreset)
        self.save_btn.clicked.connect(self.savePreset)
        self.load_btn.clicked.connect(self.loadPresetList)
        self.delete_btn.clicked.connect(self.deletePreset)

        random_layout = QtWidgets.QVBoxLayout()
        self.main_layout.addLayout(random_layout)
        random_layout.addWidget(QtWidgets.QLabel("Randomization Options:"))

        self.random_color_cb = QtWidgets.QCheckBox("Random Color")
        self.random_rough_cb = QtWidgets.QCheckBox("Random Roughness")
        self.random_metal_cb = QtWidgets.QCheckBox("Random Metallic")

        random_layout.addWidget(self.random_color_cb)
        random_layout.addWidget(self.random_rough_cb)
        random_layout.addWidget(self.random_metal_cb)

        bottom_layout = QtWidgets.QHBoxLayout()
        self.main_layout.addLayout(bottom_layout)

        self.reset_btn = QtWidgets.QPushButton("Reset")
        self.clear_btn = QtWidgets.QPushButton("Clear")

        for b in [self.reset_btn, self.clear_btn]:
            bottom_layout.addWidget(b)

        self.reset_btn.clicked.connect(self.clearUI)
        self.clear_btn.clicked.connect(self.clearUI)

    def loadPresetList(self):
        self.preset_list.clear()
        self.presets = []

        preset_dir = os.path.join(script_dir, "presets")
        for f in os.listdir(preset_dir):
            if f.endswith(".json"):
                path = os.path.join(preset_dir, f)
                try:
                    import json
                    with open(path, "r") as jf:
                        preset = json.load(jf)
                        self.presets.append(preset)

                    item = QtWidgets.QListWidgetItem(preset["name"])
                    icon_path = preset.get("iconPath", None)
                    if icon_path and os.path.exists(icon_path):
                        item.setIcon(QtGui.QIcon(icon_path))

                    self.preset_list.addItem(item)

                except Exception as e:
                    print(f"Failed to load preset {f}: {e}")


    def getCurrentSelection(self):
        sel = cmds.ls(selection=True)
        if sel:
            self.object_field.setText(", ".join(sel))
            self.object_field.setStyleSheet("""
                QLineEdit {
                    background-color: #eceae1;
                    color: #167a5f;
                    font-weight: bold;
                    border: 2px solid #00a97f;
                    border-radius: 6px;
                    padding: 3px 6px;
                }
            """)
        else:
            self.object_field.setText("No object selected")
            QtWidgets.QMessageBox.warning(self, "No Selection", "Please select an object in the viewport.")

    def getSelectedPreset(self):
        item = self.preset_list.currentItem()
        if not item:
            QtWidgets.QMessageBox.warning(self, "No Preset", "Please select a preset.")
            return None
        name = item.text()
        return next((p for p in self.presets if p["name"] == name), None)

    def applyPreset(self):
        sel = cmds.ls(selection=True)
        if not sel:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Select an object first.")
            return

        if hasattr(self, "last_preview_preset") and self.last_preview_preset:
            preset = self.last_preview_preset
        else:
            preset = self.getSelectedPreset()
            if not preset:
                return
            preset["randomColor"] = self.random_color_cb.isChecked()
            preset["randomRoughness"] = self.random_rough_cb.isChecked()
            preset["randomMetallic"] = self.random_metal_cb.isChecked()
            preset = util.randomizeMaterial(preset)

        material, sg = util.createMaterialFromPreset(preset)
        for obj in sel:
            cmds.select(obj)
            cmds.sets(forceElement=sg)
        QtWidgets.QMessageBox.information(self, "Applied", f"Material '{material}' assigned to selection.")

    def previewPreset(self):
        preset = self.getSelectedPreset()
        if not preset:
            return

        temp_preset = dict(preset)
        temp_preset["randomColor"] = self.random_color_cb.isChecked()
        temp_preset["randomRoughness"] = self.random_rough_cb.isChecked()
        temp_preset["randomMetallic"] = self.random_metal_cb.isChecked()

        randomized = util.randomizeMaterial(temp_preset)
        self.last_preview_preset = randomized  

        util.previewPresetInUI(self, randomized)

    def savePreset(self):
        preset = self.getSelectedPreset()
        if not preset:
            QtWidgets.QMessageBox.warning(self, "No Preset", "Please select a preset to duplicate or base from.")
            return

        data_to_save = getattr(self, "last_preview_preset", preset)

        dialog = QtWidgets.QInputDialog(self)
        dialog.setWindowTitle("Save Preset")
        dialog.setLabelText("Enter new preset name:")

        dialog.setStyleSheet("""
            QInputDialog {
                background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                                  stop:0 #167a5f, stop:1 #54a89c);
                border-radius: 10px;
            }
            QLabel {
                color: #ffffff;
                font-weight: bold;
                font-size: 10pt;
            }
            QLineEdit {
                background-color: #eceae1;
                color: #167a5f;
                border: 2px solid #00a97f;
                border-radius: 6px;
                padding: 4px 6px;
                selection-background-color: #54a89c;
                selection-color: white;
            }
            QPushButton {
                background-color: #eceae1;
                color: #167a5f;
                font-weight: bold;
                border-radius: 8px;
                padding: 6px;
            }
            QPushButton:hover {
                background-color: #f8de91;
            }
        """)

        if dialog.exec() == QtWidgets.QDialog.Accepted:
            name = dialog.textValue()
            if name:
                data = dict(data_to_save)
                data["name"] = name
                util.savePresetData(name, data)

                preset_dir = os.path.join(script_dir, "presets")
                icon_path = data.get("iconPath", os.path.join(preset_dir, f"{name}.png"))
                icon = QtGui.QIcon(icon_path) if os.path.exists(icon_path) else QtGui.QIcon()

                item = QtWidgets.QListWidgetItem(icon, name)
                self.preset_list.addItem(item)
                self.preset_list.scrollToBottom()

                QtWidgets.QMessageBox.information(self, "Saved", f"Preset '{name}' saved successfully.")

    def deletePreset(self):
        preset = self.getSelectedPreset()
        if preset:
            util.deletePreset(preset["name"])
            self.loadPresetList()

    def clearUI(self):
        self.object_field.clear()
        self.preset_list.clearSelection()
        self.random_color_cb.setChecked(False)
        self.random_rough_cb.setChecked(False)
        self.random_metal_cb.setChecked(False)
        self.preview_frame.setStyleSheet("background-color: #444; border-radius: 75px;")

def run():
    global ui
    try:
        ui.close()
    except:
        pass
    ptr = wrapInstance(int(omui.MQtUtil.mainWindow()), QtWidgets.QWidget)
    ui = MaterialQuickSwapPro(parent=ptr)
    ui.show()
