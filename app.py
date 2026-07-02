import json
import os
import hashlib
import time
from datetime import datetime

class RickshawHisaab:
    def __init__(self):
        self.app_name = "Rickshaw Hisaab (Fleet Manager)"
        self.data_file = "rickshaw_data_v6.json"
        self.audit_file = "audit_history.txt"
        
        self.data = self.load_data()
        self.partners_list = self.data.get("partners_list", ["Jazib Ali", "M. Abdullah Ch", "Agha Changaiz Khan"])
        self.vehicles = self.data.get("vehicles", {})
        self.profiles = self.data.get("profiles", self.initialize_profiles())
        self.users = self.data.get("users", self.initialize_users())
        
        self.current_user = None

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def initialize_profiles(self):
        profiles = {
            "Driver": {"name": "Not Set", "contact": "Not Set", "cnic_no": "Not Set"}
        }
        for partner in self.partners_list:
            profiles[partner] = {"name": partner, "contact": "Not Set", "role": "Partner/Owner"}
        return profiles

    def initialize_users(self):
        users = {
            "Driver": {"pin": "0000", "is_new": True, "role": "driver"}
        }
        for partner in self.partners_list:
            users[partner] = {"pin": "0000", "is_new": True, "role": "partner"}
        return users

    def load_data(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as file:
                return json.load(file)
        return {"vehicles": {}, "profiles": {}, "partners_list": [], "users": {}}

    def save_data(self):
        self.data["vehicles"] = self.vehicles
        self.data["profiles"] = self.profiles
        self.data["partners_list"] = self.partners_list
        self.data["users"] = self.users
        with open(self.data_file, 'w') as file:
            json.dump(self.data, file, indent=4)

    def write_audit_log(self, log_message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        user_tag = f"[{self.current_user}]" if self.current_user else "[SYSTEM]"
        raw_string = f"[{timestamp}] {user_tag} {log_message}"
        signature = hashlib.md5(raw_string.encode()).hexdigest()[:8]
        
        with open(self.audit_file, 'a') as file:
            file.write(f"{raw_string} | Hash: {signature}\n")

    def login_screen(self):
        self.clear_screen()
        print("*"*45)
        print(f"🛺 WELCOME TO {self.app_name.upper()} 🛺")
        print("*"*45)
        
        while True:
            entered_username = input("\nEnter your username (or type 'exit' to quit): ").strip()
            
            if entered_username.lower() == 'exit':
                return False
                
            # Case-insensitive username check
            matched_user = None
            for u in self.users.keys():
                if u.lower() == entered_username.lower():
                    matched_user = u
                    break
                    
            if not matched_user:
                print("❌ User not found. Please check your spelling and try again.")
                continue
                
            # PIN Verification
            pin_attempts = 3
            while pin_attempts > 0:
                entered_pin = input(f"Enter 4-digit PIN for {matched_user}: ").strip()
                if entered_pin == self.users[matched_user]["pin"]:
                    self.current_user = matched_user
                    
                    if self.users[matched_user].get("is_new", False):
                        self.change_pin()
                    
                    print(f"\n✅ Login successful! Welcome, {self.current_user}.")
                    time.sleep(1.5)
                    return True
                else:
                    pin_attempts -= 1
                    print(f"❌ Incorrect PIN. {pin_attempts} attempts remaining.")
            
            print("\nToo many failed attempts. Try again later.")
            time.sleep(2)
            self.clear_screen()

    def change_pin(self):
        print("\n⚠️ Security Alert: You need to set a new PIN.")
        while True:
            new_pin = input("Enter a new 4-digit PIN: ").strip()
            if len(new_pin) == 4 and new_pin.isdigit():
                confirm_pin = input("Confirm new PIN: ").strip()
                if new_pin == confirm_pin:
                    self.users[self.current_user]["pin"] = new_pin
                    self.users[self.current_user]["is_new"] = False
                    self.save_data()
                    self.write_audit_log(f"User changed their PIN.")
                    print("✅ PIN successfully updated!")
                    time.sleep(1.5)
                    break
                else:
                    print("❌ PINs do not match. Try again.")
            else:
                print("❌ PIN must be exactly 4 numbers.")

    def edit_my_profile(self):
        self.clear_screen()
        print(f"--- 📝 Edit Profile: {self.current_user} ---")
        profile = self.profiles[self.current_user]
        
        for key in profile.keys():
            if key in ["role", "name"]: # Prevent changing core identity/role
                continue
            formatted_key = key.replace("_", " ").title()
            current_val = profile[key]
            
            new_val = input(f"Enter new {formatted_key} (Current: {current_val}) [Press Enter to keep]: ")
            if new_val.strip() != "":
                profile[key] = new_val.strip()
                
        self.save_data()
        self.write_audit_log(f"PROFILE UPDATE: Updated their own profile details.")
        print(f"\n✅ Profile updated successfully!")
        input("\nPress Enter to return to menu...")

    def add_new_partner(self):
        self.clear_screen()
        print("--- ➕ Add New Partner ---")
        if self.users[self.current_user]["role"] != "partner":
            print("❌ Access Denied: Only existing partners can add new partners.")
            time.sleep(2)
            return

        new_name = input("Enter new partner's full username/name: ").strip()
        
        if not new_name:
            print("❌ Name cannot be empty.")
            time.sleep(1.5)
            return
            
        # Check if user already exists (case-insensitive)
        if any(u.lower() == new_name.lower() for u in self.users.keys()):
            print("❌ This user already exists in the system.")
            time.sleep(2)
            return
            
        # Add to lists and initialize accounts
        self.partners_list.append(new_name)
        self.profiles[new_name] = {"name": new_name, "contact": "Not Set", "role": "Partner/Owner"}
        self.users[new_name] = {"pin": "0000", "is_new": True, "role": "partner"}
        
        self.save_data()
        self.write_audit_log(f"NEW PARTNER ADDED: {new_name}")
        print(f"\n✅ {new_name} has been added as a partner! Their default PIN is 0000.")
        input("\nPress Enter to return to menu...")

    def select_vehicle(self):
        if not self.vehicles:
            return self.add_vehicle()
        print("\n--- Select Vehicle ---")
        vids = list(self.vehicles.keys())
        for i, vid in enumerate(vids, 1): print(f"{i}. {vid}")
        print(f"{len(vids) + 1}. Add a New Vehicle")
        while True:
            try:
                c = int(input("Select: "))
                if 1 <= c <= len(vids): return vids[c - 1]
                elif c == len(vids) + 1: return self.add_vehicle()
            except ValueError: pass

    def add_vehicle(self):
        vid = input("Enter New Vehicle Reg (e.g., RIK-1234): ").strip().upper()
        if vid not in self.vehicles:
            self.vehicles[vid] = {"records": []}
            self.save_data()
            self.write_audit_log(f"NEW VEHICLE ADDED: {vid}")
        return vid

    def get_valid_date(self):
        while True:
            d = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()
            if not d: return datetime.now().strftime("%Y-%m-%d")
            try:
                datetime.strptime(d, "%Y-%m-%d")
                return d
            except ValueError:
                print("❌ Use format YYYY-MM-DD.")

    def add_daily_record(self):
        self.clear_screen()
        print(f"--- 📝 Add Daily Record ---")
        vid = self.select_vehicle()
        date = self.get_valid_date()

        try:
            rev = float(input("Gross revenue (Rs): "))
            fuel = float(input("Fuel cost (Rs): "))
            liters = float(input("Fuel consumed (Liters): "))
            dist = float(input("Distance driven (km): "))
            maint = float(input("Maintenance/Wear & Tear cost (Rs) [0 if none]: "))
        except ValueError:
            print("❌ Invalid input! Numbers only.")
            time.sleep(2)
            return

        net = rev - fuel
        driver_cut = net * 0.50
        pool = driver_cut - maint
        share = pool / len(self.partners_list)
        mileage = (dist / liters) if liters > 0 else 0

        record = {
            "date": date, "gross_revenue": rev, "fuel_cost": fuel,
            "fuel_liters": liters, "distance_km": dist, "mileage_km_per_liter": round(mileage, 2),
            "wear_and_tear_cost": maint, "driver_payout": driver_cut,
            "partners_pool_net": pool, "individual_shares": {p: round(share, 2) for p in self.partners_list}
        }

        self.vehicles[vid]["records"].append(record)
        self.vehicles[vid]["records"].sort(key=lambda x: x['date'])
        self.save_data()
        self.write_audit_log(f"ADDED RECORD | Veh: {vid} | Date: {date} | Gross: Rs{rev}")
        
        print("\n✅ Daily record saved securely!")
        input("\nPress Enter to return to menu...")

    def my_dashboard(self):
        self.clear_screen()
        print("="*40)
        print(f"👤 PERSONAL DASHBOARD: {self.current_user.upper()} 👤")
        print("="*40)
        
        total_earned = 0
        for vid, data in self.vehicles.items():
            records = data.get("records", [])
            vid_earned = 0
            for r in records:
                if self.users[self.current_user]["role"] == "driver":
                    vid_earned += r.get("driver_payout", 0)
                else:
                    vid_earned += r.get("individual_shares", {}).get(self.current_user, 0)
            
            if vid_earned > 0:
                print(f"Earnings from {vid}: Rs {vid_earned:,.2f}")
                total_earned += vid_earned

        print("-" * 40)
        print(f"💰 TOTAL LIFETIME EARNINGS: Rs {total_earned:,.2f}")
        print("="*40)
        input("\nPress Enter to return to menu...")

    def view_summary(self):
        self.clear_screen()
        print("--- 📈 Fleet Business Summary ---")
        if not self.vehicles:
            print("No data available.")
            time.sleep(2)
            return
            
        vid = self.select_vehicle()
        records = self.vehicles[vid].get("records", [])
        
        if not records:
            print(f"No records found for {vid}.")
            time.sleep(2)
            return

        print("\n" + "="*40)
        print(f"📈 FULL FLEET REPORT: {vid} 📈")
        print("="*40)
        print(f"Total Gross Revenue: Rs {sum(r['gross_revenue'] for r in records):,.2f}")
        print(f"Total Fuel Expenses: Rs {sum(r['fuel_cost'] for r in records):,.2f}")
        print(f"Total Wear & Tear:   Rs {sum(r['wear_and_tear_cost'] for r in records):,.2f}")
        print(f"Total Driver Payout: Rs {sum(r['driver_payout'] for r in records):,.2f}")
        print("-" * 40)
        print("💰 PARTNER SPLITS 💰")
        
        partner_totals = {}
        for r in records:
            for p_name, p_share in r['individual_shares'].items():
                partner_totals[p_name] = partner_totals.get(p_name, 0) + p_share
                
        for partner, total in partner_totals.items():
            print(f"  * {partner}: Rs {total:,.2f}")
        print("="*40)
        input("\nPress Enter to return to menu...")

    def view_audit_log(self):
        self.clear_screen()
        print("="*70)
        print("🔒 IMMUTABLE AUDIT HISTORY 🔒")
        print("="*70)
        if os.path.exists(self.audit_file):
            with open(self.audit_file, 'r') as file:
                print(file.read())
        else:
            print("No audit history exists yet.")
        print("="*70)
        input("\nPress Enter to return to menu...")

    def run(self):
        while True:
            if not self.current_user:
                if not self.login_screen():
                    self.clear_screen()
                    print("Exiting. Goodbye!")
                    break

            self.clear_screen()
            print("*"*45)
            print(f"🛺 {self.app_name.upper()} 🛺")
            print(f"   Logged in as: {self.current_user} ({self.users[self.current_user]['role'].title()})")
            print("*"*45)
            print("1. ➕ Add a New Daily Record")
            print("2. 👤 View My Personal Dashboard")
            print("3. 📈 View Full Fleet Summary")
            print("4. 📝 Edit My Profile")
            
            # Show "Add New Partner" only if the user is a partner
            if self.users[self.current_user]["role"] == "partner":
                print("5. 🤝 Add a New Partner")
                
            print("6. 🔒 View Audit Log")
            print("7. 🔑 Change My PIN")
            print("8. 🚪 Log Out")
            
            choice = input("\nSelect an option: ")
            
            if choice == '1': self.add_daily_record()
            elif choice == '2': self.my_dashboard()
            elif choice == '3': self.view_summary()
            elif choice == '4': self.edit_my_profile()
            elif choice == '5' and self.users[self.current_user]["role"] == "partner":
                self.add_new_partner()
            elif choice == '6': self.view_audit_log()
            elif choice == '7': self.change_pin()
            elif choice == '8':
                self.current_user = None
                print("Logging out...")
                time.sleep(1)
            else:
                print("Invalid choice. Please try again.")
                time.sleep(1)

if __name__ == "__main__":
    app = RickshawHisaab()
    app.run()
