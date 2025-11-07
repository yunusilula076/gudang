import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import json, os

DATA_FILE = "inventory.json"

# ---------- FUNGSI DASAR ----------
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------- FUNGSI UTAMA ----------
def refresh_table():
    """Tampilkan data barang sesuai gudang yang dipilih"""
    for item in tree.get_children():
        tree.delete(item)
    gudang = combo_gudang.get()
    if not gudang or gudang not in data:
        return
    items = data[gudang]["items"]
    for kode, item in items.items():
        tree.insert("", "end", iid=kode, values=(kode, item["nama"], item["jumlah"]))

def add_item():
    gudang = combo_gudang.get()
    if not gudang:
        messagebox.showwarning("Peringatan", "Pilih atau buat gudang terlebih dahulu!")
        return

    kode = entry_kode.get().upper()
    nama = entry_nama.get()
    jumlah = entry_jumlah.get()

    if not kode or not nama or not jumlah:
        messagebox.showwarning("Peringatan", "Semua kolom harus diisi!")
        return

    items = data[gudang]["items"]

    if kode in items:
        messagebox.showerror("Error", "Kode barang sudah ada di gudang ini!")
        return

    items[kode] = {"nama": nama, "jumlah": int(jumlah)}
    save_data(data)
    refresh_table()
    clear_form()
    messagebox.showinfo("Sukses", f"Barang berhasil ditambahkan ke {gudang}!")

def delete_item():
    gudang = combo_gudang.get()
    if not gudang:
        messagebox.showwarning("Peringatan", "Pilih gudang terlebih dahulu!")
        return

    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Peringatan", "Pilih barang yang ingin dihapus!")
        return

    kode = selected[0]
    confirm = messagebox.askyesno("Konfirmasi", f"Yakin ingin hapus barang {kode} dari {gudang}?")
    if confirm:
        del data[gudang]["items"][kode]
        save_data(data)
        refresh_table()

def clear_form():
    entry_kode.delete(0, tk.END)
    entry_nama.delete(0, tk.END)
    entry_jumlah.delete(0, tk.END)

def add_gudang():
    """Menambahkan gudang baru dengan password"""
    nama = simpledialog.askstring("Tambah Gudang", "Masukkan nama gudang baru:")
    if not nama:
        return
    if nama in data:
        messagebox.showerror("Error", "Gudang dengan nama ini sudah ada!")
        return

    password = simpledialog.askstring("Password", f"Atur password untuk {nama}:", show="*")
    if not password:
        messagebox.showwarning("Peringatan", "Password tidak boleh kosong!")
        return

    data[nama] = {"password": password, "items": {}}
    save_data(data)
    combo_gudang["values"] = list(data.keys())
    combo_gudang.set(nama)
    messagebox.showinfo("Sukses", f"Gudang '{nama}' berhasil dibuat!")
    refresh_table()

def open_gudang(event=None):
    """Minta password saat memilih gudang"""
    gudang = combo_gudang.get()
    if not gudang:
        return
    if gudang not in data:
        messagebox.showerror("Error", "Gudang tidak ditemukan!")
        return

    for _ in range(3):
        password_input = simpledialog.askstring("Kunci Gudang", f"Masukkan password untuk {gudang}:", show="*")
        if password_input is None:
            combo_gudang.set("")
            return
        if password_input == data[gudang]["password"]:
            messagebox.showinfo("Akses Diterima", f"Berhasil masuk ke {gudang} ✅")
            refresh_table()
            return
        else:
            messagebox.showerror("Akses Ditolak", "Password salah! Coba lagi.")
    messagebox.showwarning("Diblokir", "Terlalu banyak percobaan gagal.")
    combo_gudang.set("")

def change_password():
    """Ganti password gudang"""
    gudang = combo_gudang.get()
    if not gudang or gudang not in data:
        messagebox.showwarning("Peringatan", "Pilih gudang terlebih dahulu!")
        return

    old_pass = simpledialog.askstring("Ubah Password", f"Masukkan password lama untuk {gudang}:", show="*")
    if old_pass != data[gudang]["password"]:
        messagebox.showerror("Error", "Password lama salah!")
        return

    new_pass = simpledialog.askstring("Ubah Password", "Masukkan password baru:", show="*")
    if not new_pass:
        messagebox.showwarning("Peringatan", "Password baru tidak boleh kosong!")
        return

    data[gudang]["password"] = new_pass
    save_data(data)
    messagebox.showinfo("Sukses", f"Password untuk {gudang} berhasil diubah!")

def delete_gudang():
    """Hapus seluruh gudang"""
    gudang = combo_gudang.get()
    if not gudang:
        messagebox.showwarning("Peringatan", "Pilih gudang yang ingin dihapus!")
        return

    confirm = messagebox.askyesno("Konfirmasi Hapus Gudang", f"⚠️ Yakin ingin hapus gudang '{gudang}' beserta semua datanya?")
    if confirm:
        del data[gudang]
        save_data(data)
        combo_gudang.set("")
        combo_gudang["values"] = list(data.keys())
        for item in tree.get_children():
            tree.delete(item)
        messagebox.showinfo("Sukses", f"Gudang '{gudang}' berhasil dihapus!")

# ---------- FITUR TAMBAH / KURANG STOK ----------
def tambah_stok():
    gudang = combo_gudang.get()
    if not gudang or gudang not in data:
        messagebox.showwarning("Peringatan", "Pilih gudang terlebih dahulu!")
        return
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Peringatan", "Pilih barang yang ingin ditambah stoknya!")
        return
    kode = selected[0]
    items = data[gudang]["items"]
    jumlah_tambah = simpledialog.askinteger("Tambah Stok", f"Masukkan jumlah stok yang ingin ditambahkan untuk {kode}:")
    if jumlah_tambah is None or jumlah_tambah <= 0:
        return
    items[kode]["jumlah"] += jumlah_tambah
    save_data(data)
    refresh_table()
    messagebox.showinfo("Sukses", f"Stok {kode} bertambah {jumlah_tambah} unit!")

def kurang_stok():
    gudang = combo_gudang.get()
    if not gudang or gudang not in data:
        messagebox.showwarning("Peringatan", "Pilih gudang terlebih dahulu!")
        return
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Peringatan", "Pilih barang yang ingin dikurangi stoknya!")
        return
    kode = selected[0]
    items = data[gudang]["items"]
    jumlah_kurang = simpledialog.askinteger("Kurangi Stok", f"Masukkan jumlah stok yang ingin dikurangi untuk {kode}:")
    if jumlah_kurang is None or jumlah_kurang <= 0:
        return
    if jumlah_kurang > items[kode]["jumlah"]:
        messagebox.showerror("Error", "Jumlah pengurangan melebihi stok yang tersedia!")
        return
    items[kode]["jumlah"] -= jumlah_kurang
    save_data(data)
    refresh_table()
    messagebox.showinfo("Sukses", f"Stok {kode} berkurang {jumlah_kurang} unit!")

# ---------- GUI SETUP ----------
root = tk.Tk()
root.title("📦 Aplikasi Stok Multi-Gudang (Tanpa Harga + Edit Stok)")
root.geometry("820x580")
root.resizable(False, False)

# Data awal
data = load_data()

# ---------- PILIH GUDANG ----------
frame_gudang = tk.LabelFrame(root, text="Pilih Gudang", padx=10, pady=10)
frame_gudang.pack(fill="x", padx=10, pady=5)

tk.Label(frame_gudang, text="Gudang:").pack(side="left")
combo_gudang = ttk.Combobox(frame_gudang, state="readonly", width=30)
combo_gudang.pack(side="left", padx=5)
combo_gudang["values"] = list(data.keys())
combo_gudang.bind("<<ComboboxSelected>>", open_gudang)

btn_new_gudang = tk.Button(frame_gudang, text="➕ Tambah Gudang", command=add_gudang, bg="#3498DB", fg="white")
btn_new_gudang.pack(side="left", padx=5)

btn_change_pass = tk.Button(frame_gudang, text="🔑 Ubah Password", command=change_password, bg="#9B59B6", fg="white")
btn_change_pass.pack(side="left", padx=5)

btn_delete_gudang = tk.Button(frame_gudang, text="🗑️ Hapus Gudang", command=delete_gudang, bg="#E74C3C", fg="white")
btn_delete_gudang.pack(side="left", padx=5)

# ---------- INPUT BARANG ----------
frame_input = tk.LabelFrame(root, text="Tambah Barang", padx=10, pady=10)
frame_input.pack(fill="x", padx=10, pady=5)

tk.Label(frame_input, text="Kode").grid(row=0, column=0)
tk.Label(frame_input, text="Nama").grid(row=0, column=1)
tk.Label(frame_input, text="Jumlah").grid(row=0, column=2)

entry_kode = tk.Entry(frame_input, width=10)
entry_nama = tk.Entry(frame_input, width=20)
entry_jumlah = tk.Entry(frame_input, width=10)

entry_kode.grid(row=1, column=0, padx=5)
entry_nama.grid(row=1, column=1, padx=5)
entry_jumlah.grid(row=1, column=2, padx=5)

btn_add = tk.Button(frame_input, text="Tambah Barang", command=add_item, bg="#4CAF50", fg="white")
btn_add.grid(row=1, column=3, padx=5)
btn_clear = tk.Button(frame_input, text="Clear", command=clear_form, bg="#777", fg="white")
btn_clear.grid(row=1, column=4, padx=5)

# ---------- TABEL ----------
frame_table = tk.Frame(root)
frame_table.pack(fill="both", expand=True, padx=10, pady=5)

columns = ("Kode", "Nama", "Jumlah")
tree = ttk.Treeview(frame_table, columns=columns, show="headings", height=15)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center")

tree.pack(side="left", fill="both", expand=True)

scrollbar = ttk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
scrollbar.pack(side="right", fill="y")
tree.configure(yscrollcommand=scrollbar.set)

# ---------- TOMBOL AKSI BARANG ----------
frame_buttons = tk.Frame(root)
frame_buttons.pack(pady=10)

btn_tambah_stok = tk.Button(frame_buttons, text="➕ Tambah Stok", command=tambah_stok, bg="#27AE60", fg="white", width=15)
btn_tambah_stok.grid(row=0, column=0, padx=5)

btn_kurang_stok = tk.Button(frame_buttons, text="➖ Kurangi Stok", command=kurang_stok, bg="#F39C12", fg="white", width=15)
btn_kurang_stok.grid(row=0, column=1, padx=5)

btn_delete = tk.Button(frame_buttons, text="🗑️ Hapus Barang", command=delete_item, bg="#C0392B", fg="white", width=15)
btn_delete.grid(row=0, column=2, padx=5)

root.mainloop()
