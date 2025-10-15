import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import numpy as np

# --------------------------
# 1. 2値化関数
# --------------------------
def threshold_image(img, mode, sliders):
    img_array = np.array(img)

    if mode == "HSV":
        import cv2
        img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)

    mask = np.ones(img_array.shape[:2], dtype=bool)
    for i, key in enumerate(["R","G","B"] if mode=="RGB" else ["H","S","V"]):
        min_val = sliders[key]["min"]
        max_val = sliders[key]["max"]
        mask &= (img_array[:,:,i] >= min_val) & (img_array[:,:,i] <= max_val)

    result = np.zeros_like(mask, dtype=np.uint8)
    result[mask] = 255
    return Image.fromarray(result)

# --------------------------
# 2. キャンバス表示関数
# --------------------------
def display_image_on_canvas(canvas, img):
    canvas.update_idletasks()
    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()

    img_copy = img.copy()
    img_copy.thumbnail((canvas_width, canvas_height))
    photo = ImageTk.PhotoImage(img_copy)

    canvas.config(image=photo, text="")
    canvas.image = photo  # 参照保持

# --------------------------
# 3. GUI
# --------------------------
def create_linked_slider(parent, label_text, max_value, update_callback=None):
    frame = tk.Frame(parent)
    tk.Label(frame, text=f"{label_text} 範囲設定", font=("Arial", 10, "bold")).pack()

    slider_min = tk.Scale(frame, from_=0, to=max_value, orient=tk.HORIZONTAL, length=200, label=f"{label_text}_min")
    slider_min.set(0)
    slider_min.pack()
    entry_min = tk.Entry(frame, width=6, justify="center")
    entry_min.insert(0, "0")
    entry_min.pack(pady=2)

    slider_max = tk.Scale(frame, from_=0, to=max_value, orient=tk.HORIZONTAL, length=200, label=f"{label_text}_max")
    slider_max.set(max_value)
    slider_max.pack()
    entry_max = tk.Entry(frame, width=6, justify="center")
    entry_max.insert(0, str(max_value))
    entry_max.pack(pady=2)

    def slider_update_min(value):
        entry_min.delete(0, tk.END)
        entry_min.insert(0, str(int(float(value))))
        if slider_min.get() > slider_max.get():
            slider_max.set(slider_min.get())
            entry_max.delete(0, tk.END)
            entry_max.insert(0, str(slider_max.get()))
        if update_callback:
            update_callback()

    def slider_update_max(value):
        entry_max.delete(0, tk.END)
        entry_max.insert(0, str(int(float(value))))
        if slider_max.get() < slider_min.get():
            slider_min.set(slider_max.get())
            entry_min.delete(0, tk.END)
            entry_min.insert(0, str(slider_min.get()))
        if update_callback:
            update_callback()

    slider_min.config(command=slider_update_min)
    slider_max.config(command=slider_update_max)

    def entry_update_min(event=None):
        try:
            val = int(entry_min.get())
            val = max(0, min(max_value, val))
            slider_min.set(val)
        except ValueError:
            pass
        if update_callback:
            update_callback()

    def entry_update_max(event=None):
        try:
            val = int(entry_max.get())
            val = max(0, min(max_value, val))
            slider_max.set(val)
        except ValueError:
            pass
        if update_callback:
            update_callback()

    entry_min.bind("<Return>", entry_update_min)
    entry_max.bind("<Return>", entry_update_max)

    return {"frame": frame, "slider_min": slider_min, "slider_max": slider_max,
            "entry_min": entry_min, "entry_max": entry_max}


def setup_gui(root):
    root.title("Color Threshold Tool - 左右レイアウト")
    root.geometry("1000x700")  # 横長にする

    # 左右フレーム
    frame_left = tk.Frame(root)
    frame_left.pack(side="left", fill="both", expand=True, padx=5, pady=5)

    frame_right = tk.Frame(root)
    frame_right.pack(side="right", fill="y", padx=5, pady=5)

    # 左側：画像表示
    canvas = tk.Label(frame_left, text="画像プレビュー", bg="#ddd", width=60, height=30)
    canvas.pack(fill="both", expand=True)

    original_img = {"img": None}  # 元画像を保持

    # 右側：操作パネル
    def update_image():
        if original_img["img"] is None:
            return
        sliders = {}
        keys = ["R","G","B"] if mode_var.get()=="RGB" else ["H","S","V"]
        for key in keys:
            s = slider_values[key]
            sliders[key] = {"min": s["slider_min"].get(), "max": s["slider_max"].get()}
        bin_img = threshold_image(original_img["img"], mode_var.get(), sliders)
        display_image_on_canvas(canvas, bin_img)

    # 画像選択ボタン
    def load_image():
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp")])
        if path:
            original_img["img"] = Image.open(path).convert("RGB")
            update_image()

    btn_load = tk.Button(frame_right, text="画像を開く", command=load_image)
    btn_load.pack(pady=5)

    # カラーモード切替
    mode_var = tk.StringVar(value="HSV")
    tk.Radiobutton(frame_right, text="HSV", variable=mode_var, value="HSV", command=update_image).pack(anchor="w")
    tk.Radiobutton(frame_right, text="RGB", variable=mode_var, value="RGB", command=update_image).pack(anchor="w")

    # スライダー設定
    frame_hsv = tk.LabelFrame(frame_right, text="HSV閾値設定", padx=5, pady=5)
    frame_hsv.pack(pady=5)
    slider_values = {}
    for key, max_val in zip(["H","S","V"], [179,255,255]):
        slider_values[key] = create_linked_slider(frame_hsv, key, max_val, update_image)
        slider_values[key]["frame"].pack(pady=2)

    frame_rgb = tk.LabelFrame(frame_right, text="RGB閾値設定", padx=5, pady=5)
    slider_values_rgb = {}
    for key, max_val in zip(["R","G","B"], [255,255,255]):
        slider_values[key] = create_linked_slider(frame_rgb, key, max_val, update_image)
        slider_values[key]["frame"].pack(pady=2)

    # モード切替
    def switch_mode(*args):
        if mode_var.get() == "HSV":
            frame_rgb.pack_forget()
            frame_hsv.pack()
        else:
            frame_hsv.pack_forget()
            frame_rgb.pack()
    mode_var.trace_add("write", switch_mode)

    return {"canvas": canvas, "slider_values": slider_values, "mode_var": mode_var}


# 実行
if __name__ == "__main__":
    root = tk.Tk()
    widgets = setup_gui(root)
    root.mainloop()
