"""Restricted WP14 interface. No production training path is active in this package."""

def reject_real_fitting():
    raise PermissionError('WP14 FORMAL FITTING NO-GO: no real loader, backward or optimizer path is enabled')

if __name__=='__main__':
    reject_real_fitting()

