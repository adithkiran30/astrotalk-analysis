from extended_engine import generate_full_report, format_full_report

def main():
    print("=== Astrology + Numerology CLI ===\n")

    name = input("Enter your name: ").strip()
    dob = input("Enter your DOB (DD/MM/YYYY): ").strip()
    mobile = input("Enter your mobile number: ").strip()
    time_of_birth = input("Enter your time of birth (HH:MM, optional): ").strip()
    source_mode = input("Enter source mode (south_indian/cheiro) [default south_indian]: ").strip()

    if not time_of_birth:
        time_of_birth = None

    if source_mode not in ("south_indian", "cheiro"):
        source_mode = "south_indian"

    report = generate_full_report(
        name=name,
        dob=dob,
        mobile=mobile,
        time_of_birth=time_of_birth,
        source_mode=source_mode,
    )

    print("\n--- OUTPUT REPORT ---\n")
    print(format_full_report(report))


if __name__ == "__main__":
    main()