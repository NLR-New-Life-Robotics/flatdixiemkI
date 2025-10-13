import sys
from flatline_dixie import chat

def main():
    print("\n=== Flatline Dixie Mark I ===")
    print("Advanced Security Analysis and Hardening System")
    print("Type 'help' for commands, 'exit' to quit.")
    print("\nFeatures:")
    print("- System security checks and analysis")
    print("- Comprehensive security hardening")
    print("- SSH, SMB, and network security")
    print("- Rootkit scanning and boot verification")
    print("- Quantum-safe cryptography assessment")
    print("")
    quantum_ready = False
    while True:
        try:
            user_input = input("[You] > ").strip()
            if user_input.lower() in ("exit", "quit"):
                print("Goodbye.")
                break
            response = chat.handle_input(user_input)
            print(f"[Dixie] > {response}")
            # Only ask the quantum-safe question if system is hybrid crypto ready and not already asked
            if not quantum_ready and chat.is_hybrid_crypto_ready():
                print("\n[Dixie] > Is the network the box resides on a Quantum Safe System? (i.e., Can it defend against quantum-driven attacks?)")
                print("[Dixie] > (Hybrid crypto readiness detected: Post-Quantum Cryptography, Quantum Key Distribution, Zero Trust Architecture, Cryptoagility)")
                quantum_ready = True
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            break

if __name__ == "__main__":
    main()
