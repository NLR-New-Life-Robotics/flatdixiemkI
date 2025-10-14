#!/usr/bin/env python3
"""
Standalone Security Hardening Script
This provides a command-line interface to the security hardening functions
"""

import sys
import argparse
from flatline_dixie.checks import (
    ssh_hardening_check,
    smb_hardening_check, 
    system_hardening_check,
    anti_spying_check,
    inetd_check,
    block_remote_apps,
    loopback_restriction,
)
from flatline_dixie.checks.security_hardening import (
    scan_rootkits,
    verify_boot_partitions,
    install_security_tools,
    run_full_hardening
)


def main():
    parser = argparse.ArgumentParser(
        description='Flatline Dixie Security Hardening System'
    )
    
    parser.add_argument(
        'action',
        choices=[
            'check_ssh', 'check_smb', 'check_system', 'check_anti_spying',
                'harden_ssh', 'harden_smb', 'harden_system', 'harden_inetd', 'harden_remote_apps', 'harden_loopback', 'harden_all', 'disable_spying',
                'scan_rootkits', 'verify_boot', 'install_tools',
                'summary_ssh', 'summary_smb', 'summary_system', 'summary_inetd', 'summary_remote_apps', 'summary_loopback', 'summary_anti_spying',
            'firewall_export', 'harden_firewall', 'summary_firewall'
        ],
        help='Action to perform'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without executing (for hardening actions)'
    )
    
    args = parser.parse_args()
    
    # Check actions (non-destructive)
    if args.action == 'check_ssh':
        ok, msg = ssh_hardening_check.verify_ssh_hardening()
        print(f"SSH Security: {'OK' if ok else 'ISSUES'}")
        print(msg)
        return 0 if ok else 1
    
    elif args.action == 'check_smb':
        ok, msg = smb_hardening_check.verify_smb_security()
        print(f"SMB Security: {'OK' if ok else 'ISSUES'}")
        print(msg)
        return 0 if ok else 1
    
    elif args.action == 'check_system':
        ok, msg = system_hardening_check.verify_system_hardening()
        print(f"System Security: {'OK' if ok else 'ISSUES'}")
        print(msg)
        return 0 if ok else 1
    
    elif args.action == 'check_anti_spying':
        ok, msg = anti_spying_check.verify_anti_spying()
        print(f"Anti-Spying Protection: {'OK' if ok else 'ISSUES'}")
        print(msg)
        return 0 if ok else 1
    
    # Hardening actions (potentially destructive)
    elif args.action == 'harden_ssh':
        success, msg = ssh_hardening_check.apply_ssh_hardening(dry_run=args.dry_run)
        action_type = "would be applied" if args.dry_run else "applied"
        print(f"SSH hardening {action_type}: {'SUCCESS' if success else 'FAILED'}")
        print(msg)
        return 0 if success else 1
    
    elif args.action == 'harden_smb':
        success, msg = smb_hardening_check.apply_smb_hardening(dry_run=args.dry_run)
        action_type = "would be applied" if args.dry_run else "applied"
        print(f"SMB hardening {action_type}: {'SUCCESS' if success else 'FAILED'}")
        print(msg)
        return 0 if success else 1
    
    elif args.action == 'harden_system':
        success, msg = system_hardening_check.apply_full_hardening(dry_run=args.dry_run)
        action_type = "would be applied" if args.dry_run else "applied"
        print(f"Full system hardening {action_type}: {'SUCCESS' if success else 'FAILED'}")
        print(msg)
        return 0 if success else 1

    elif args.action == 'harden_inetd':
        success, msg = inetd_check.apply_inetd_hardening(dry_run=args.dry_run)
        action_type = "would be applied" if args.dry_run else "applied"
        print(f"inetd/xinetd hardening {action_type}: {'SUCCESS' if success else 'FAILED'}")
        print(msg)
        return 0 if success else 1

    elif args.action == 'harden_remote_apps':
        result = block_remote_apps.apply_remote_app_block(dry_run=args.dry_run)
        action_type = "would be applied" if args.dry_run else "applied"
        print(f"Remote application blocking {action_type}: {'SUCCESS' if result.get('success') else 'FAILED'}")
        print(result.get('message', ''))
        if result.get('errors'):
            print("Errors:")
            for err in result['errors']:
                print(f"  - {err}")
        return 0 if result.get('success') else 1

    elif args.action == 'harden_loopback':
        result = loopback_restriction.apply_loopback_block(dry_run=args.dry_run)
        action_type = "would be applied" if args.dry_run else "applied"
        print(f"Loopback restriction {action_type}: {'SUCCESS' if result.get('success') else 'FAILED'}")
        print(result.get('message', ''))
        if result.get('errors'):
            print("Errors:")
            for err in result['errors']:
                print(f"  - {err}")
        return 0 if result.get('success') else 1
    
    elif args.action == 'disable_spying':
        success, msg = anti_spying_check.apply_anti_spying_hardening(dry_run=args.dry_run)
        action_type = "would be applied" if args.dry_run else "applied"
        print(f"Anti-spying measures {action_type}: {'SUCCESS' if success else 'FAILED'}")
        print(msg)
        return 0 if success else 1
    
    elif args.action == 'harden_all':
        result = run_full_hardening(dry_run=args.dry_run)
        action_type = "would be applied" if args.dry_run else "applied"
        print(f"Complete hardening {action_type}: {'SUCCESS' if result['success'] else 'FAILED'}")
        print(result['message'])
        if result.get('report'):
            print("\nDetailed Report:")
            print(result['report'])
        return 0 if result['success'] else 1
    
    # Security scanning actions
    elif args.action == 'scan_rootkits':
        result = scan_rootkits(dry_run=args.dry_run)
        print(f"Rootkit scan: {result['message']}")
        if result.get('results'):
            print("Scan Results:")
            for tool, data in result['results'].items():
                if data.get('installed'):
                    print(f"  {tool}: {data.get('output', 'No output')}")
                else:
                    print(f"  {tool}: Not installed")
        return 0 if result['success'] else 1
    
    elif args.action == 'verify_boot':
        result = verify_boot_partitions(dry_run=args.dry_run)
        print(f"Boot verification: {result['message']}")
        if result.get('partitions'):
            print("Partition Status:")
            for partition, data in result['partitions'].items():
                if data.get('exists'):
                    clean = "CLEAN" if data.get('clean') else "ISSUES"
                    print(f"  {partition}: {clean}")
                else:
                    print(f"  {partition}: Not found")
        return 0 if result['success'] else 1
    
    elif args.action == 'install_tools':
        result = install_security_tools(dry_run=args.dry_run)
        print(f"Security tools installation: {result['message']}")
        if result.get('tools'):
            print(f"Tools: {', '.join(result['tools'])}")
        return 0 if result['success'] else 1
    
    # Summary actions
    elif args.action == 'summary_ssh':
        print(ssh_hardening_check.get_ssh_hardening_summary())
        return 0
    
    elif args.action == 'summary_smb':
        print(smb_hardening_check.get_smb_security_summary())
        return 0
    
    elif args.action == 'summary_system':
        print(system_hardening_check.get_system_hardening_summary())
        return 0

    elif args.action == 'summary_inetd':
        print(inetd_check.get_inetd_summary())
        return 0

    elif args.action == 'summary_remote_apps':
        print(block_remote_apps.get_remote_app_summary())
        return 0

    elif args.action == 'summary_loopback':
        print(loopback_restriction.get_loopback_summary())
        return 0
    
    elif args.action == 'summary_anti_spying':
        print(anti_spying_check.get_anti_spying_summary())
        return 0

    elif args.action == 'firewall_export':
        from flatline_dixie.checks import firewall_security
        result = firewall_security.export_firewall_security(dry_run=args.dry_run)
        print(result.get('message', 'Firewall export completed'))
        if result.get('summary'):
            print("\nSummary:\n" + result['summary'])
        return 0 if result.get('success') else 1

    elif args.action == 'harden_firewall':
        from flatline_dixie.checks import firewall_security
        result = firewall_security.apply_firewall_hardening(dry_run=args.dry_run)
        print(result.get('message', 'Firewall hardening completed'))
        actions = result.get('hardening_actions', [])
        if actions:
            print("\nActions:")
            for action in actions:
                print(f"  - {action}")
        return 0 if result.get('success') else 1

    elif args.action == 'summary_firewall':
        from flatline_dixie.checks import firewall_security
        print(firewall_security.get_firewall_summary())
        return 0
    
    else:
        print(f"Unknown action: {args.action}")
        return 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)