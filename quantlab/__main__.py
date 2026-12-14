import argparse,json
from .data import demo,load_csv
from .strategies import REGISTRY
from .agents import evaluate
from .courses import lesson,COURSES,OPTION_COURSES
from .backtest import Config
from .hull_lessons import LESSONS,advanced_lesson

def main():
    p=argparse.ArgumentParser(description='Northstar Quant Lab'); sub=p.add_subparsers(dest='command',required=True); sub.add_parser('list'); sub.add_parser('gui'); c=sub.add_parser('course'); c.add_argument('name',choices=[*COURSES,*OPTION_COURSES,*LESSONS]); b=sub.add_parser('backtest'); b.add_argument('name',choices=REGISTRY); b.add_argument('--csv'); b.add_argument('--output'); b.add_argument('--capital',type=float,default=100000); b.add_argument('--fee',type=float,default=2); b.add_argument('--slippage',type=float,default=5); a=p.parse_args()
    if a.command=='list': print('\n'.join(REGISTRY))
    elif a.command=='course':print(advanced_lesson(a.name) if a.name in LESSONS else lesson(a.name))
    elif a.command=='gui':
        from .gui import main as launch; launch()
    else:
        prices=load_csv(a.csv) if a.csv else demo(); print('USER CSV' if a.csv else 'SYNTHETIC DEMO — NOT MARKET DATA'); result,train,test=evaluate(prices,a.name,Config(capital=a.capital,fee_bps=a.fee,slippage_bps=a.slippage)); print(json.dumps(result,indent=2));
        if a.output: test.to_csv(a.output)
if __name__=='__main__': main()
