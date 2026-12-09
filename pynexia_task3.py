from pathlib import Path
import qrcode
from qrcode.constants import (
    ERROR_CORRECT_H,
    ERROR_CORRECT_L,
    ERROR_CORRECT_M,
    ERROR_CORRECT_Q,
)

ERROR_LEVELS = {
    "L": ERROR_CORRECT_L,
    "M": ERROR_CORRECT_M,
    "Q": ERROR_CORRECT_Q,
    "H": ERROR_CORRECT_H,
}


def build_wifi_payload(ssid: str, password: str, security: str = "WPA", hidden: bool = False) -> str:
    hidden_str = "true" if hidden else "false"
    return f"WIFI:T:{security};S:{ssid};P:{password};H:{hidden_str};;"


def build_vcard_payload(name: str, phone: str, email: str, org: str = "") -> str:
    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"FN:{name}",
        f"N:{name};;;;",
    ]
    if org:
        lines.append(f"ORG:{org}")
    if phone:
        lines.append(f"TEL;TYPE=CELL:{phone}")
    if email:
        lines.append(f"EMAIL:{email}")
    lines.append("END:VCARD")
    return "\n".join(lines)


def generate_qr_image(
    data: str,
    output_file: str,
    fill_color: str = "black",
    back_color: str = "white",
    border: int = 4,
    error_level: str = "M",
) -> Path:
    ec = ERROR_LEVELS.get(error_level.upper(), ERROR_CORRECT_M)
    qr = qrcode.QRCode(
        version=None,
        error_correction=ec,
        box_size=10,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color=fill_color, back_color=back_color)
    out_path = Path(output_file)
    if out_path.suffix.lower() in {".jpg", ".jpeg"}:
        img = img.convert("RGB")
        img.save(out_path, format="JPEG")
    else:
        if out_path.suffix.lower() != ".png":
            out_path = out_path.with_suffix(".png")
        img.save(out_path, format="PNG")
    return out_path


def main() -> None:
    print("=== QR Code Generator ===")
    print("1. Text / URL")
    print("2. Wi-Fi Credentials")
    print("3. vCard Contact")
    mode = input("Choose input type (1/2/3): ").strip()

    if mode == "2":
        ssid = input("Wi-Fi SSID: ").strip()
        password = input("Wi-Fi Password: ").strip()
        security = input("Security (WPA/WEP/nopass) [WPA]: ").strip() or "WPA"
        payload = build_wifi_payload(ssid, password, security)
    elif mode == "3":
        name = input("Full Name: ").strip()
        phone = input("Phone Number: ").strip()
        email = input("Email: ").strip()
        org = input("Organization (optional): ").strip()
        payload = build_vcard_payload(name, phone, email, org)
    else:
        payload = input("Enter text or URL: ").strip()

    if not payload:
        print("Payload cannot be empty.")
        return

    fill_color = input("QR foreground color [black]: ").strip() or "black"
    back_color = input("QR background color [white]: ").strip() or "white"
    border_raw = input("Border thickness in boxes [4]: ").strip()
    border = int(border_raw) if border_raw.isdigit() else 4
    ec_level = input("Error correction (L/M/Q/H) [M]: ").strip().upper() or "M"
    filename = input("Output filename (e.g., my_qr.png or my_qr.jpg): ").strip() or "qrcode_output.png"

    try:
        saved = generate_qr_image(payload, filename, fill_color, back_color, border, ec_level)
        print(f"QR code saved to: {saved.resolve()}")
    except Exception as exc:
        print(f"Failed to generate QR code: {exc}")


if __name__ == "__main__":
    main()