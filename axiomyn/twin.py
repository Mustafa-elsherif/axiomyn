def project(t,horizon_seconds=60):
    # Uncalibrated first-order thermal surrogate.
    equilibrium=25+85*t.load+.6*t.vibration
    return round(equilibrium+(t.temperature-equilibrium)*.96**(horizon_seconds/5),3)
