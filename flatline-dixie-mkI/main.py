# Flatline Dixie Mark I

import sys
from flatline_dixie.checks.inetd_check import perform_inetd_checks
from flatline_dixie.checks.windows_check import perform_windows_checks

def chat_loop():
    print("Welcome to Flatline Dixie Mark I - Your Security Assistant")
    print("Type 'exit' to quit the program.")
    
    while True:
        user_input = input("You: ")
        
        if user_input.lower() == 'exit':
            print("Exiting the program. Stay secure!")
            break
        
        handle_command(user_input)

def handle_command(command):
    if command == "check inetd":
        print("Performing inetd/xinetd security checks...")
        perform_inetd_checks()
    elif command == "check windows":
        print("Performing Windows security checks...")
        perform_windows_checks()
    else:
        print("Unknown command. Please try again.")

if __name__ == "__main__":
    chat_loop()