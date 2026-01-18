import tkinter as tk
from tkinter import ttk
from ip_conv import convert


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IP地址与IP段转换")
        self.geometry("840x640")
        self.mode = tk.StringVar(value="single")
        self.target = tk.StringVar(value="range")
        self.single_value = tk.StringVar()
        self.copy_hint = tk.StringVar()
        self._build_ui()

    def _build_ui(self):
        container = ttk.Frame(self, padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(container, text="IP地址与IP段转换", font=("Arial", 16))
        title.pack(anchor="w")
        subtitle = ttk.Label(
            container,
            text="支持 IPv4 与 IPv6，如 125.76.82.*、180.114.*、10.*、125.76.82.1~125.76.82.255、125.76.82.1/24、2001:db8::1/64",
        )
        subtitle.pack(anchor="w", pady=(4, 12))

        modes_frame = ttk.LabelFrame(container, text="转换模式")
        modes_frame.pack(fill=tk.X, pady=6)
        ttk.Radiobutton(modes_frame, text="单个转换", variable=self.mode, value="single", command=self._toggle_inputs).pack(side=tk.LEFT, padx=8, pady=6)
        ttk.Radiobutton(modes_frame, text="批量转换", variable=self.mode, value="batch", command=self._toggle_inputs).pack(side=tk.LEFT, padx=8, pady=6)

        targets_frame = ttk.LabelFrame(container, text="转换目标")
        targets_frame.pack(fill=tk.X, pady=6)
        ttk.Radiobutton(targets_frame, text="范围", variable=self.target, value="range").pack(side=tk.LEFT, padx=8, pady=6)
        ttk.Radiobutton(targets_frame, text="通配符", variable=self.target, value="wildcard").pack(side=tk.LEFT, padx=8, pady=6)
        ttk.Radiobutton(targets_frame, text="CIDR", variable=self.target, value="cidr").pack(side=tk.LEFT, padx=8, pady=6)

        self.single_frame = ttk.LabelFrame(container, text="单个输入")
        self.single_frame.pack(fill=tk.X, pady=6)
        ttk.Entry(self.single_frame, textvariable=self.single_value).pack(fill=tk.X, padx=8, pady=8)
        actions = ttk.Frame(self.single_frame)
        actions.pack(fill=tk.X, padx=8, pady=(0, 8))
        ttk.Button(actions, text="转换", command=self._convert_single).pack(side=tk.LEFT)
        ttk.Button(actions, text="清空", command=self._clear_single).pack(side=tk.LEFT, padx=8)

        self.batch_frame = ttk.LabelFrame(container, text="批量输入（每行一条）")
        self.batch_frame.pack(fill=tk.BOTH, expand=True, pady=6)
        self.batch_text = tk.Text(self.batch_frame, height=10)
        self.batch_text.pack(fill=tk.BOTH, padx=8, pady=8, expand=True)
        batch_actions = ttk.Frame(self.batch_frame)
        batch_actions.pack(fill=tk.X, padx=8, pady=(0, 8))
        ttk.Button(batch_actions, text="转换", command=self._convert_batch).pack(side=tk.LEFT)
        ttk.Button(batch_actions, text="清空", command=self._clear_batch).pack(side=tk.LEFT, padx=8)

        self.result_frame = ttk.LabelFrame(container, text="结果")
        self.result_frame.pack(fill=tk.BOTH, expand=True, pady=6)
        self.result_container = ttk.Frame(self.result_frame)
        self.result_container.pack(fill=tk.BOTH, expand=True)

        self._toggle_inputs()

    def _toggle_inputs(self):
        m = self.mode.get()
        if m == "single":
            self.single_frame.pack(fill=tk.X, pady=6)
            self.batch_frame.pack_forget()
        else:
            self.batch_frame.pack(fill=tk.BOTH, expand=True, pady=6)
            self.single_frame.pack_forget()
        self._clear_result()

    def _clear_result(self):
        for w in self.result_container.winfo_children():
            w.destroy()
        self.copy_hint.set("")

    def _value_for_target(self, res):
        if self.target.get() == "wildcard":
            v = res.get("通配符", "")
            rng = res.get("范围", "")
            if "无法用" in v and "~" not in rng and rng:
                return rng
            return v
        if self.target.get() == "cidr":
            return res.get("CIDR", "")
        return res.get("范围", "")

    def _copy_text(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        self.copy_hint.set("已复制到剪贴板")
        self.after(1800, lambda: self.copy_hint.set(""))

    def _clear_single(self):
        self.single_value.set("")
        self._clear_result()

    def _clear_batch(self):
        self.batch_text.delete("1.0", tk.END)
        self._clear_result()

    def _convert_single(self):
        s = self.single_value.get().strip()
        self._clear_result()
        if not s:
            ttk.Label(self.result_container, text="请输入内容").pack(anchor="w", padx=8, pady=8)
            return
        try:
            res = convert(s)
            grid = ttk.Frame(self.result_container)
            grid.pack(fill=tk.X, padx=8, pady=8)
            for i, k in enumerate(("原始输入", "输入类型", "范围", "通配符", "CIDR")):
                ttk.Label(grid, text=k, width=12).grid(row=i, column=0, sticky="w", pady=2)
                ttk.Label(grid, text=res.get(k, "")).grid(row=i, column=1, sticky="w", pady=2)
            target_val = self._value_for_target(res)
            copy_row = ttk.Frame(self.result_container)
            copy_row.pack(fill=tk.X, padx=8, pady=8)
            entry = ttk.Entry(copy_row)
            entry.insert(0, target_val)
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
            ttk.Button(copy_row, text="复制", command=lambda: self._copy_text(target_val)).pack(side=tk.LEFT, padx=8)
            ttk.Label(self.result_container, textvariable=self.copy_hint, foreground="#0f5fd6").pack(anchor="e", padx=8)
        except Exception as e:
            ttk.Label(self.result_container, text=f"错误：{e}", foreground="#d4380d").pack(anchor="w", padx=8, pady=8)

    def _convert_batch(self):
        content = self.batch_text.get("1.0", tk.END)
        lines = [ln.strip() for ln in content.splitlines()]
        self._clear_result()
        out_lines = []
        errors = []
        idx = 0
        for i, ln in enumerate(lines, 1):
            if not ln:
                continue
            try:
                res = convert(ln)
                out_lines.append(self._value_for_target(res))
                idx += 1
            except Exception as e:
                errors.append(f"条目 {i}：错误：{e}（原始输入：{ln}）")
        row = ttk.Frame(self.result_container)
        row.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        text = tk.Text(row, height=10)
        text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        text.insert("1.0", "\n".join(out_lines))
        btns = ttk.Frame(row)
        btns.pack(side=tk.LEFT, fill=tk.Y, padx=8)
        ttk.Button(btns, text="复制全部", command=lambda: self._copy_text("\n".join(out_lines))).pack(pady=4)
        ttk.Label(self.result_container, textvariable=self.copy_hint, foreground="#0f5fd6").pack(anchor="e", padx=8)
        if errors:
            ttk.Label(self.result_container, text="\n".join(errors), foreground="#d4380d", wraplength=780, justify=tk.LEFT).pack(anchor="w", padx=8, pady=8)


if __name__ == "__main__":
    app = App()
    app.mainloop()
