import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox

FIREBEETLE_IP = "192.168.132.50"
TCP_PORT = 3333

class FireBeetleClientApp:
    def __init__(self, mainWidget):
        self.root = mainWidget
        self.root.title("FireBeetle Spoke Monitor")
        self.root.geometry("500x400")
        self.root.configure(bg="#1e1e1e")

        # --- Title ---
        tk.Label(mainWidget, text="FireBeetle Spoke Counter",
                 font=("Segoe UI", 16, "bold"), bg="#1e1e1e", fg="#00d0ff").pack(pady=10)

        # --- Status display ---
        self.status_label = tk.Label(mainWidget, text="Status: Disconnected",
                                     font=("Segoe UI", 11), bg="#1e1e1e", fg="white")
        self.status_label.pack()

        # --- Connect button ---
        self.connect_button = tk.Button(mainWidget, text="Connect", command=self.connect_to_firebeetle,
                                        bg="#0078d4", fg="white", font=("Segoe UI", 11, "bold"), width=12)
        self.connect_button.pack(pady=10)

        # --- Text area ---
        self.output_box = scrolledtext.ScrolledText(mainWidget, wrap=tk.WORD, width=58, height=15,
                                                    bg="#252526", fg="#d4d4d4", font=("Consolas", 10))
        self.output_box.pack(padx=10, pady=10)
        self.output_box.insert(tk.END, "Waiting for connection...\n")
        self.output_box.configure(state=tk.DISABLED)

        # --- Variables ---
        self.client_socket = None
        self.connected = False

    def connect_to_firebeetle(self):
        """Connect to FireBeetle over TCP"""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((FIREBEETLE_IP, TCP_PORT))
            self.connected = True
            self.status_label.config(text=f"Status: Connected to {FIREBEETLE_IP}", fg="#00ff00")
            self.connect_button.config(state=tk.DISABLED)

            # Start thread for receiving data
            threading.Thread(target=self.receive_data, daemon=True).start()

        except Exception as e:
            messagebox.showerror("Connection Failed", f"Could not connect:\n{e}")
            self.status_label.config(text="Status: Disconnected", fg="red")

    def receive_data(self):
        """Receive data from FireBeetle and update GUI"""
        while self.connected:
            try:
                data = self.client_socket.recv(1024)
                if not data:
                    raise ConnectionError("Connection closed by FireBeetle.")
                message = data.decode().strip()
                self.update_output(message)
            except Exception as e:
                self.update_output(f"[Error] {e}")
                self.connected = False
                self.status_label.config(text="Status: Disconnected", fg="red")
                self.connect_button.config(state=tk.NORMAL)
                break

    def update_output(self, text):
        """Display incoming messages in the text box"""
        self.output_box.configure(state=tk.NORMAL)
        self.output_box.insert(tk.END, text + "\n")
        self.output_box.yview(tk.END)
        self.output_box.configure(state=tk.DISABLED)

# --- Main program ---
if __name__ == "__main__":
    root = tk.Tk()
    FireBeetleClientApp(root)
    root.mainloop()
