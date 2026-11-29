import argparse, logging
from pathlib import Path
from .pipeline import generate_tasks, prepare_dataset, verify_outputs
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
def main():
 parser=argparse.ArgumentParser(prog="myai",description="MyAI Phase 1 dataset tools (offline)")
 sub=parser.add_subparsers(dest="command",required=True)
 g=sub.add_parser("generate"); g.add_argument("--count",type=int,default=100); g.add_argument("--out",default="data/raw/tasks.jsonl")
 p=sub.add_parser("prepare"); p.add_argument("--input",default="data/raw/tasks.jsonl")
 sub.add_parser("verify")
 args=parser.parse_args()
 if args.command=="generate": generate_tasks(args.count,Path(args.out))
 elif args.command=="prepare": prepare_dataset(Path(args.input))
 elif args.command=="verify": verify_outputs()
if __name__=="__main__": main()
