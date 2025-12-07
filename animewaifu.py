import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk


def has_transparency(img: Image.Image) -> bool:
    # adapted from a common PIL solution
    if img.info.get("transparency", None) is not None:
        return True
    if img.mode == "P":
        transparent_index = img.info.get("transparency", -1)
        for count, index in img.getcolors():
            if index == transparent_index:
                return True
    elif img.mode == "RGBA":
        extrema = img.getextrema()
        # extrema[3] is the alpha channel minima/maxima
        if extrema[3][0] < 255:
            return True
    return False


class GIFPlayer(tk.Label):
    def load(self, filepath):
        try:
            im = Image.open(filepath)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file: {e}")
            return False

        # check transparency
        is_transparent = has_transparency(im)
        messagebox.showinfo("GIF Info", f"Transparent background? {'Yes' if is_transparent else 'No'}")

        # extract frames
        frames = []
        try:
            for i in range(im.n_frames):
                im.seek(i)
                frame = im.copy().convert("RGBA")
                frames.append(ImageTk.PhotoImage(frame))
        except EOFError:
            pass

        if not frames:
            messagebox.showerror("Error", "No frames found in GIF")
            return False

        # get frame delay (ms)
        delay = im.info.get("duration", 100)

        self.frames = frames
        self.delay = delay
        self.frame_index = 0

        # start animation
        self.after(self.delay, self._animate)
        return True

    def _animate(self):
        frame = self.frames[self.frame_index]
        self.config(image=frame)
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.after(self.delay, self._animate)


def choose_and_play():
    filepath = filedialog.askopenfilename(
        title="Select GIF file",
        filetypes=[("GIF Files", "*.gif")]
    )
    if filepath:
        player.load(filepath)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("GIF Player")

    btn = tk.Button(root, text="Open GIF", command=choose_and_play)
    btn.pack(pady=10)

    player = GIFPlayer(root)
    player.pack()

    root.mainloop()
