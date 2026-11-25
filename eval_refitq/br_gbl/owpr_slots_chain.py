"""owpr.py's wchain with the merged candidates' store of the slot study (owslots imports set owpr.STOREC), so that the
slot layouts' selection indices match."""
import owslots  # noqa: F401  (sets owpr.STOREC from the rule's counts)
import owpr

if __name__ == "__main__":
    owpr.main()
