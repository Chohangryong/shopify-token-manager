import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import threading

from token_store import load_config, save_config
from auth import request_token
from graphql_client import query_scopes, test_token

API_VERSIONS = ["2026-07", "2026-04", "2026-01", "2025-10", "2025-07"]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Shopify Token Manager")
        self.geometry("620x700")
        self.resizable(False, False)

        self.config_data = load_config()
        self._build_ui()
        self._load_fields()
        self._update_status()

    def _build_ui(self):
        # --- 설정 영역 ---
        settings = ttk.LabelFrame(self, text="설정", padding=10)
        settings.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(settings, text="Store URL:").grid(row=0, column=0, sticky="w")
        self.shop_var = tk.StringVar()
        shop_frame = ttk.Frame(settings)
        shop_frame.grid(row=0, column=1, sticky="ew", pady=2)
        ttk.Entry(shop_frame, textvariable=self.shop_var, width=30).pack(side="left")
        ttk.Label(shop_frame, text=".myshopify.com").pack(side="left")

        ttk.Label(settings, text="Client ID:").grid(row=1, column=0, sticky="w")
        self.client_id_var = tk.StringVar()
        ttk.Entry(settings, textvariable=self.client_id_var, width=40).grid(row=1, column=1, sticky="ew", pady=2)

        ttk.Label(settings, text="Client Secret:").grid(row=2, column=0, sticky="w")
        self.secret_var = tk.StringVar()
        self.secret_entry = ttk.Entry(settings, textvariable=self.secret_var, width=40, show="*")
        self.secret_entry.grid(row=2, column=1, sticky="ew", pady=2)
        self.secret_visible = False
        ttk.Button(settings, text="표시", width=5, command=self._toggle_secret).grid(row=2, column=2, padx=(5, 0))

        ttk.Label(settings, text="API Version:").grid(row=3, column=0, sticky="w")
        self.version_var = tk.StringVar(value="2026-04")
        ttk.Combobox(settings, textvariable=self.version_var, values=API_VERSIONS, state="readonly", width=15).grid(
            row=3, column=1, sticky="w", pady=2
        )

        self.disable_ssl_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            settings,
            text="SSL 검증 비활성화 (회사 프록시/Megapi 환경에서 체크)",
            variable=self.disable_ssl_var,
        ).grid(row=4, column=0, columnspan=3, sticky="w", pady=(5, 0))

        ttk.Button(settings, text="저장", command=self._save_settings).grid(row=5, column=1, sticky="e", pady=(5, 0))
        settings.columnconfigure(1, weight=1)

        # --- 토큰 상태 영역 ---
        status = ttk.LabelFrame(self, text="토큰 상태", padding=10)
        status.pack(fill="x", padx=10, pady=5)

        self.status_label = ttk.Label(status, text="토큰 없음", font=("", 11))
        self.status_label.pack(anchor="w")
        self.token_label = ttk.Label(status, text="")
        self.token_label.pack(anchor="w")
        self.scope_label = ttk.Label(status, text="")
        self.scope_label.pack(anchor="w")

        btn_frame = ttk.Frame(status)
        btn_frame.pack(fill="x", pady=(10, 0))
        ttk.Button(btn_frame, text="토큰 발급", command=self._issue_token).pack(side="left", padx=(0, 5))
        ttk.Button(btn_frame, text="토큰 갱신", command=self._issue_token).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="토큰 검증", command=self._verify_token).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="권한 조회", command=self._query_scopes).pack(side="left", padx=5)

        # --- Scope 테이블 ---
        scope_frame = ttk.LabelFrame(self, text="권한(Scope) 목록", padding=10)
        scope_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("handle", "description")
        self.scope_tree = ttk.Treeview(scope_frame, columns=columns, show="headings", height=8)
        self.scope_tree.heading("handle", text="Handle")
        self.scope_tree.heading("description", text="Description")
        self.scope_tree.column("handle", width=180)
        self.scope_tree.column("description", width=380)
        scrollbar = ttk.Scrollbar(scope_frame, orient="vertical", command=self.scope_tree.yview)
        self.scope_tree.configure(yscrollcommand=scrollbar.set)
        self.scope_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- 로그 영역 ---
        log_frame = ttk.LabelFrame(self, text="로그", padding=5)
        log_frame.pack(fill="x", padx=10, pady=(5, 10))

        self.log_text = tk.Text(log_frame, height=5, state="disabled", font=("Consolas", 9))
        self.log_text.pack(fill="x")

    def _load_fields(self):
        self.shop_var.set(self.config_data.get("shop", ""))
        self.client_id_var.set(self.config_data.get("client_id", ""))
        self.secret_var.set(self.config_data.get("client_secret", ""))
        self.version_var.set(self.config_data.get("api_version", "2026-04"))
        self.disable_ssl_var.set(self.config_data.get("disable_ssl", False))

    def _toggle_secret(self):
        self.secret_visible = not self.secret_visible
        self.secret_entry.configure(show="" if self.secret_visible else "*")

    def _save_settings(self):
        self.config_data["shop"] = self.shop_var.get().strip()
        self.config_data["client_id"] = self.client_id_var.get().strip()
        self.config_data["client_secret"] = self.secret_var.get().strip()
        self.config_data["api_version"] = self.version_var.get()
        self.config_data["disable_ssl"] = self.disable_ssl_var.get()
        save_config(self.config_data)
        self._log("설정 저장 완료")

    def _update_status(self):
        token = self.config_data.get("access_token", "")
        expires_at = self.config_data.get("expires_at", "")

        if not token:
            self.status_label.configure(text="● 토큰 없음", foreground="gray")
            self.token_label.configure(text="")
            self.scope_label.configure(text="")
        else:
            masked = token[:4] + "****" + token[-4:] if len(token) > 8 else "****"
            self.token_label.configure(text=f"토큰: {masked}")
            self.scope_label.configure(text=f"Scope: {self.config_data.get('scope', '')}")

            if expires_at:
                try:
                    exp = datetime.fromisoformat(expires_at)
                    remaining = exp - datetime.now()
                    if remaining.total_seconds() > 0:
                        hours = int(remaining.total_seconds() // 3600)
                        minutes = int((remaining.total_seconds() % 3600) // 60)
                        self.status_label.configure(
                            text=f"● 유효 (남은시간: {hours}h {minutes:02d}m)", foreground="green"
                        )
                    else:
                        self.status_label.configure(text="● 만료됨", foreground="red")
                except ValueError:
                    self.status_label.configure(text="● 만료시간 파싱 오류", foreground="orange")

        self.after(60000, self._update_status)

    def _issue_token(self):
        shop = self.shop_var.get().strip()
        client_id = self.client_id_var.get().strip()
        client_secret = self.secret_var.get().strip()

        if not all([shop, client_id, client_secret]):
            messagebox.showwarning("입력 오류", "Store URL, Client ID, Client Secret을 모두 입력하세요")
            return

        self._log("토큰 발급 요청 중...")

        verify_ssl = not self.disable_ssl_var.get()

        def _do():
            try:
                result = request_token(shop, client_id, client_secret, verify_ssl=verify_ssl)
                self.config_data["access_token"] = result["access_token"]
                self.config_data["expires_at"] = result["expires_at"]
                self.config_data["scope"] = result.get("scope", "")
                self.config_data["shop"] = shop
                self.config_data["client_id"] = client_id
                self.config_data["client_secret"] = client_secret
                self.config_data["api_version"] = self.version_var.get()
                self.config_data["disable_ssl"] = self.disable_ssl_var.get()
                save_config(self.config_data)
                self.after(0, lambda: self._log(f"토큰 발급 성공 (expires_in: {result.get('expires_in', '?')})"))
                self.after(0, self._update_status)
            except PermissionError as e:
                self.after(0, lambda: self._log(f"권한 오류: {e}"))
            except ValueError as e:
                self.after(0, lambda: self._log(f"인증 오류: {e}"))
            except requests.ConnectionError:
                self.after(0, lambda: self._log("네트워크 연결을 확인하세요"))
            except Exception as e:
                self.after(0, lambda: self._log(f"오류: {e}"))

        threading.Thread(target=_do, daemon=True).start()

    def _verify_token(self):
        token = self.config_data.get("access_token", "")
        shop = self.shop_var.get().strip()
        version = self.version_var.get()

        if not token:
            self._log("검증할 토큰이 없습니다. 먼저 토큰을 발급하세요.")
            return

        self._log("토큰 검증 중...")
        verify_ssl = not self.disable_ssl_var.get()

        def _do():
            try:
                shop_name = test_token(shop, version, token, verify_ssl=verify_ssl)
                self.after(0, lambda: self._log(f"토큰 유효 — 스토어: {shop_name}"))
            except ValueError as e:
                self.after(0, lambda: self._log(f"토큰 무효: {e}"))
            except requests.ConnectionError:
                self.after(0, lambda: self._log("네트워크 연결을 확인하세요"))
            except Exception as e:
                self.after(0, lambda: self._log(f"오류: {e}"))

        threading.Thread(target=_do, daemon=True).start()

    def _query_scopes(self):
        token = self.config_data.get("access_token", "")
        shop = self.shop_var.get().strip()
        version = self.version_var.get()

        if not token:
            self._log("토큰이 없습니다. 먼저 토큰을 발급하세요.")
            return

        self._log("권한 조회 중...")
        verify_ssl = not self.disable_ssl_var.get()

        def _do():
            try:
                scopes = query_scopes(shop, version, token, verify_ssl=verify_ssl)
                self.after(0, lambda: self._display_scopes(scopes))
                self.after(0, lambda: self._log(f"scope 조회 완료 ({len(scopes)}개 권한)"))
            except ValueError as e:
                self.after(0, lambda: self._log(f"토큰 오류: {e}"))
            except requests.ConnectionError:
                self.after(0, lambda: self._log("네트워크 연결을 확인하세요"))
            except Exception as e:
                self.after(0, lambda: self._log(f"오류: {e}"))

        threading.Thread(target=_do, daemon=True).start()

    def _display_scopes(self, scopes: list[dict]):
        for item in self.scope_tree.get_children():
            self.scope_tree.delete(item)
        for s in scopes:
            self.scope_tree.insert("", "end", values=(s.get("handle", ""), s.get("description", "")))

    def _log(self, msg: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"{timestamp}  {msg}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")


if __name__ == "__main__":
    import requests  # noqa: F811 — needed for exception types in callbacks
    app = App()
    app.mainloop()
