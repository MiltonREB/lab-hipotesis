"""Read-only scientific catalog, with optional external registry head."""
import argparse
import json
from lab.proposiciones_matematicas import catalogar


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",required=True)
    p.add_argument("--head")
    args=p.parse_args()
    print(json.dumps(catalogar(args.db,args.head),ensure_ascii=False,
                     sort_keys=True,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
