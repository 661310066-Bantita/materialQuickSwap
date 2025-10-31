import maya.cmds as cmds
import os
import json
import random

PRESET_DIR = os.path.join(os.path.dirname(__file__), "presets")

def ensurePresetDir():
    if not os.path.exists(PRESET_DIR):
        os.makedirs(PRESET_DIR)

def loadPresets():
    ensurePresetDir()
    presets = []
    for f in os.listdir(PRESET_DIR):
        if f.endswith(".json"):
            file_path = os.path.join(PRESET_DIR, f)
            if os.path.getsize(file_path) == 0:
                print(f"Warning: Preset file '{f}' is empty. Skipping.")
                continue
            try:
                with open(file_path, "r") as fp:
                    data = json.load(fp)
                    presets.append(data)
            except json.JSONDecodeError as e:
                print(f"Warning: Failed to load '{f}' as JSON: {e}")
    return presets

def createMaterialFromPreset(preset):
    mat_name = preset.get("name", "NewMaterial")
    original_name = mat_name
    i = 1
    while cmds.objExists(mat_name):
        mat_name = f"{original_name}_{i}"
        i += 1

    material = cmds.shadingNode("aiStandardSurface", asShader=True, name=mat_name)

    if "weight" in preset:
        val = preset["weight"]
        if isinstance(val, list):
            val = val[0]
        cmds.setAttr(f"{material}.base", val)
    else:
        cmds.setAttr(f"{material}.base", 1.0) 

    if "baseColor" in preset:
        color = preset["baseColor"]
        cmds.setAttr(f"{material}.baseColor", color[0], color[1], color[2], type="double3")

    if "roughness" in preset:
        cmds.setAttr(f"{material}.specularRoughness", preset["roughness"])

    if "metallic" in preset:
        cmds.setAttr(f"{material}.metalness", preset["metallic"])

    if "transmission" in preset:
        cmds.setAttr(f"{material}.transmission", preset["transmission"])

    if "ior" in preset:
        cmds.setAttr(f"{material}.specularIOR", preset["ior"])

    sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=f"{material}SG")
    cmds.connectAttr(f"{material}.outColor", f"{sg}.surfaceShader", force=True)

    print(f"✅ Created material '{material}' with shading group '{sg}'")
    return material, sg

def applyPresetToObject(obj, preset):
    if not cmds.objExists(obj):
        print(f"[Warning] Object '{obj}' not found.")
        return

    mat, sg = createMaterialFromPreset(preset)

    try:
        cmds.select(obj)
        cmds.hyperShade(assign=mat)
        print(f"🎨 Applied material '{mat}' to '{obj}' successfully.")
    except Exception as e:
        print(f"[Error] Failed to apply material: {e}")

def savePreset(self):
    preset = self.getSelectedPreset()
    if not preset:
        QtWidgets.QMessageBox.warning(self, "No Preset", "Please select a preset to duplicate or base from.")
        return

    data_to_save = getattr(self, "last_preview_preset", preset)

    name, ok = QtWidgets.QInputDialog.getText(self, "Save Preset", "Enter new preset name:")
    if ok and name:
        data = dict(data_to_save)
        data["name"] = name
        util.savePresetData(name, data)

        self.presets.append(data)

        preset_dir = os.path.join(script_dir, "presets")
        icon_path = data.get("iconPath", os.path.join(preset_dir, f"{name}.png"))
        if os.path.exists(icon_path):
            icon = QtGui.QIcon(icon_path)
        else:
            icon = QtGui.QIcon()

        item = QtWidgets.QListWidgetItem(icon, name)
        self.preset_list.addItem(item)
        self.preset_list.scrollToBottom()

        QtWidgets.QMessageBox.information(self, "Saved", f"Preset '{name}' saved successfully.")


def deletePreset(name):
    file_path = os.path.join(PRESET_DIR, f"{name}.json")
    if os.path.exists(file_path):
        os.remove(file_path)

def previewPresetInUI(ui, preset):
    color = preset.get("baseColor", [0.5, 0.5, 0.5])
    metal = preset.get("metallic", 0.0)
    rough = preset.get("roughness", 0.5)
    transmission = preset.get("transmission", 0.0)

    opacity = int(255 * (1.0 - transmission * 0.85)) 

    r = int(color[0] * 255)
    g = int(color[1] * 255)
    b = int(color[2] * 255)

    highlight_intensity = int(220 * metal * (1 - rough))
    r_h = min(255, r + highlight_intensity)
    g_h = min(255, g + highlight_intensity)
    b_h = min(255, b + highlight_intensity)

    gradient = f"""
        qradialgradient(cx:0.5, cy:0.5, radius:0.7, fx:0.35, fy:0.35,
            stop:0 rgba({r_h},{g_h},{b_h},{opacity}),
            stop:0.3 rgba({r_h},{g_h},{b_h},{opacity}),
            stop:0.6 rgba({r},{g},{b},{opacity}),
            stop:1 rgba({r//3},{g//3},{b//3},{opacity})
        )
    """

    ui.preview_frame.setStyleSheet(f"""
        background: {gradient};
        border-radius: 75px;
        border: 2px solid rgba(255,255,255,100);
    """)

def randomizeMaterial(preset):
    import copy
    p = copy.deepcopy(preset) 

    if p.get("randomColor"):
        p["baseColor"] = [random.random(), random.random(), random.random()]
    if p.get("randomRoughness"):
        p["roughness"] = round(random.random(), 2)
    if p.get("randomMetallic"):
        p["metallic"] = round(random.random(), 2)

    return p
