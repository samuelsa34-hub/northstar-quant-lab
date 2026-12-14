"""Tkinter desktop terminal; no network or order submission."""
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from .data import demo,load_csv
from .strategies import REGISTRY
from .pricing import *
from .courses import COURSES,OPTION_COURSES,lesson
from .backtest import Config,run
from .risk import metrics,covariance,min_variance,portfolio_vol
from .agents import evaluate
from .hull_lessons import LESSONS,advanced_lesson

class Lab(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('NORTHSTAR | Quant Research Lab'); self.geometry('1220x800'); self.minsize(900,600); self.prices=demo(); self.result=None
        self.configure(bg='#101b2c'); style=ttk.Style(self); style.theme_use('clam'); style.configure('TNotebook.Tab',padding=(18,10)); style.configure('TButton',padding=7)
        menu=tk.Menu(self); file=tk.Menu(menu,tearoff=False); file.add_command(label='Importer CSV',command=self.load); file.add_command(label='Données synthétiques',command=self.reset); file.add_command(label='Exporter backtest',command=self.export); file.add_separator(); file.add_command(label='Quitter',command=self.destroy); menu.add_cascade(label='Fichier',menu=file); self.config(menu=menu)
        tk.Label(self,text='NORTHSTAR  /  QUANT LAB',bg='#101b2c',fg='#ffffff',font=('Helvetica',23,'bold'),pady=14).pack(anchor='w',padx=20)
        self.status=tk.StringVar(value='DÉMO SYNTHÉTIQUE • Recherche uniquement • Aucun ordre réel'); tk.Label(self,textvariable=self.status,bg='#101b2c',fg='#85d7cd',pady=6).pack(anchor='w',padx=20)
        self.tabs=ttk.Notebook(self); self.tabs.pack(fill='both',expand=True,padx=12,pady=12); self.pages={}
        for name in ['Backtesting','Pricing options','Structures options','Taux & FX','Dérivés avancés','Risque','Cours','Auteur']:
            page=ttk.Frame(self.tabs,padding=12); self.tabs.add(page,text=name); self.pages[name]=page; menu.add_command(label=name,command=lambda p=page:self.tabs.select(p))
        self.make_backtest(); self.make_options(); self.make_payoff(); self.make_rates(); self.make_advanced(); self.make_risk(); self.make_course(); self.make_author()
    def action(self,func):
        try: func()
        except Exception as e: messagebox.showerror('Erreur',str(e))
    def load(self):
        path=filedialog.askopenfilename(filetypes=[('CSV','*.csv')]);
        if path:
            def f(): self.prices=load_csv(path); self.result=None; self.status.set(f'CSV utilisateur • {len(self.prices)} dates • {len(self.prices.columns)} actifs • vérifier provenance')
            self.action(f)
    def reset(self): self.prices=demo(); self.result=None; self.status.set('DÉMO SYNTHÉTIQUE • Aucun ordre réel')
    def export(self):
        if self.result is None: return messagebox.showinfo('Export','Exécuter un backtest en premier.')
        path=filedialog.asksaveasfilename(defaultextension='.csv');
        if path: self.action(lambda:self.result.to_csv(path))
    def field(self,parent,label,value):
        ttk.Label(parent,text=label).pack(side='left',padx=4); v=tk.StringVar(value=str(value)); ttk.Entry(parent,textvariable=v,width=9).pack(side='left',padx=3); return v
    def choice(self,parent,values):
        v=tk.StringVar(value=next(iter(values))); ttk.Combobox(parent,textvariable=v,values=list(values),state='readonly',width=30).pack(side='left',padx=5); return v
    def output(self,parent,height=10):
        box=tk.Text(parent,height=height,wrap='word',font=('Helvetica',12),padx=10,pady=10); box.pack(fill='both',expand=True,pady=5); return box
    def write(self,box,content): box.delete('1.0','end'); box.insert('end',content)
    def chart(self,parent):
        fig=Figure(figsize=(8,3.8),dpi=90); ax=fig.add_subplot(111); can=FigureCanvasTkAgg(fig,master=parent); can.get_tk_widget().pack(fill='both',expand=True); return fig,ax,can
    def make_backtest(self):
        p=self.pages['Backtesting']; bar=ttk.Frame(p); bar.pack(fill='x'); strategy=self.choice(bar,REGISTRY); capital=self.field(bar,'Capital',100000); fee=self.field(bar,'Frais bps',2); slip=self.field(bar,'Slippage bps',5)
        _,ax,can=self.chart(p); out=self.output(p,8)
        def calc():
            cfg=Config(capital=float(capital.get()),fee_bps=float(fee.get()),slippage_bps=float(slip.get())); name=strategy.get(); report,tr,te=evaluate(self.prices,name,cfg); self.result=run(self.prices,REGISTRY[name](self.prices),cfg); ax.clear(); ax.plot(self.result.index,self.result.equity,label='Stratégie net de coûts'); ax.plot(self.result.index,self.result.benchmark,label='Panier buy & hold brut'); ax.legend(); ax.grid(alpha=.2); can.draw(); self.write(out,'Chronologie : signal clôture t / exécution clôture t+1.\nHoldout final 30% (capital réinitialisé).\n'+pd.DataFrame({'Train':report['train'],'Holdout':report['holdout']}).to_string(float_format=lambda x:f'{x:.4f}')+'\n'+str(report['flags']))
        ttk.Button(bar,text='Lancer',command=lambda:self.action(calc)).pack(side='left')
    def option_inputs(self,p,structure=False):
        bar=ttk.Frame(p); bar.pack(fill='x'); name=self.choice(bar,STRUCTURES if structure else ['call','put']); vals=[self.field(bar,l,v) for l,v in [('Spot',100),('T années',.5),('Taux %',4),('Vol %',25),('Div %',0)]]; return bar,name,vals
    def make_options(self):
        p=self.pages['Pricing options']; bar,kind,vals=self.option_inputs(p); k=self.field(bar,'Strike',100); out=self.output(p)
        def calc():
            s,t,r,v,q=map(lambda x:float(x.get()),vals); args=(s,float(k.get()),t,r/100,v/100,kind.get(),q/100); b=bsm(*args); g=greeks(*args); mc=monte_carlo(*args); result={'Black-Scholes-Merton':b,'CRR européen':binomial(*args),'CRR américain':binomial(*args,american=True),'IV (inversion prix BSM)':implied_vol(b,s,float(k.get()),t,r/100,kind.get(),q/100),**g,**{f'MC {k}':v for k,v in mc.items()}}; self.write(out,'Prix théoriques par unité. Taux continus, volatilité constante.\n\n'+'\n'.join(f'{k:35} {v:.6f}' for k,v in result.items()))
        ttk.Button(p,text='Calculer',command=lambda:self.action(calc)).pack()
    def make_payoff(self):
        p=self.pages['Structures options']; bar,name,vals=self.option_inputs(p,True); _,ax,can=self.chart(p); out=self.output(p,6)
        def calc():
            s,t,r,v,q=[float(x.get()) for x in vals]; legs=build(name.get(),s,t,r/100,v/100,q/100); spots=np.linspace(0,2*s,301); y=pnl(legs,spots); ax.clear(); ax.plot(spots,y); ax.axhline(0,color='gray'); ax.fill_between(spots,0,y,where=y>=0,alpha=.2,color='green'); ax.fill_between(spots,0,y,where=y<0,alpha=.2,color='red'); ax.set(xlabel='Spot à échéance',ylabel='P&L / unité'); can.draw(); self.write(out,lesson(name.get())+'\n\n'+str(bounds(legs)))
        ttk.Button(bar,text='Tracer',command=lambda:self.action(calc)).pack(side='left')
    def make_rates(self):
        p=self.pages['Taux & FX']; bar=ttk.Frame(p); bar.pack(fill='x'); face=self.field(bar,'Nominal',1000); coupon=self.field(bar,'Coupon %',4); y=self.field(bar,'YTM %',5); years=self.field(bar,'Années',5); freq=self.field(bar,'Fréquence',2); out=self.output(p)
        def calc():
            result=bond(float(face.get()),float(coupon.get())/100,float(y.get())/100,float(years.get()),int(freq.get())); result['forward spot 100 (carry = coupon)']=forward(100,float(years.get()),float(y.get())/100,float(coupon.get())/100); result['swap par (courbe plate, annuel)']=swap_rate(np.exp(-float(y.get())/100*np.arange(1,6)),np.ones(5)); self.write(out,'Obligation régulière sans accrual; DV01 positif pour baisse de 1 bp.\nForward et swap illustratifs.\n\n'+'\n'.join(f'{k}: {v:.6f}' for k,v in result.items()))
        ttk.Button(bar,text='Calculer',command=lambda:self.action(calc)).pack(side='left')
    def make_advanced(self):
        p=self.pages['Dérivés avancés']; bar=ttk.Frame(p); bar.pack(fill='x'); name=self.choice(bar,LESSONS)
        row=ttk.Frame(p); row.pack(fill='x'); vals=[self.field(row,l,v) for l,v in [('Spot/F',100),('Strike',100),('T',1),('Taux %',3),('Vol %/normale',20)]]
        row2=ttk.Frame(p); row2.pack(fill='x'); barrier=self.field(row2,'Barrière',120); notional=self.field(row2,'Nominal',1000000); hazard=self.field(row2,'Hazard %',2); fee=self.field(row2,'Frais bps',2)
        _,ax,can=self.chart(p); out=self.output(p,7)
        def calc():
            n=name.get(); s,k,t,r,v=map(lambda x:float(x.get()),vals); r/=100; vv=v/100; N=float(notional.get()); ax.clear(); ax.set_axis_off()
            if n=='Black-76': result={'call':black76(s,k,t,r,vv),'put':black76(s,k,t,r,vv,'put')}
            elif n=='Bachelier': result={'call':bachelier(s,k,t,r,v),'put':bachelier(s,k,t,r,v,'put')}
            elif n=='Cash digital': result={'call':cash_digital(s,k,t,r,vv),'put':cash_digital(s,k,t,r,vv,'put')}
            elif n in ('Asian MC','Barrier MC','Lookback MC'):
                product={'Asian MC':'asian','Barrier MC':'up-and-out','Lookback MC':'lookback'}[n]; result=exotic_mc(s,k,t,r,vv,product=product,barrier=float(barrier.get()))
            elif n=='IV surface':
                strikes=np.linspace(.8*s,1.2*s,11); ts=np.array([.25,.5,1,2])*t; quotes=np.array([[bsm(s,x,y,r,vv+.2*(x/s-1)**2) for x in strikes] for y in ts]); iv=iv_surface(s,strikes,ts,quotes,r); ax.set_axis_on();
                for i,y in enumerate(ts): ax.plot(strikes,iv[i]*100,label=f'{y:g} ans')
                ax.legend(); ax.set(xlabel='Strike',ylabel='IV %'); result={'source':'primes synthétiques','IV ATM':iv[:,5].tolist()}
            elif n=='Option stress':
                stress=option_stress(s,k,t,r,vv); ax.set_axis_on(); ax.imshow(stress,aspect='auto',cmap='RdYlGn'); ax.set_xticks(range(5),['-20%','-10%','0','+10%','+20%']); ax.set_yticks(range(3),['-10 pts','0','+10 pts']);
                for i in range(3):
                    for j in range(5): ax.text(j,i,f'{stress[i,j]:.2f}',ha='center',va='center')
                result={'P&L par unité':stress.tolist()}
            elif n in ('Curve bootstrap','Swap & DV01'):
                par=r+np.arange(5)*.0025; d=bootstrap_par(par); ax.set_axis_on(); ax.plot(range(1,6),100*par,'o-',label='Par'); ax.plot(range(1,6),100*zero_rates(d),'s-',label='Zéro'); ax.plot(range(1,6),100*forward_rates(d),label='Forward'); ax.legend(); ax.set(xlabel='Années',ylabel='%'); result={'quotes synthétiques':par.tolist(),'discounts':d.tolist(),'PV par':payer_swap_pv(N,par[-1],d),'DV01 +1bp':swap_dv01(N,par[-1],par)}
            elif n=='Black swaption': result={'payer':black_swaption(N,s/100,k/100,t,r,vv,4),'receiver':black_swaption(N,s/100,k/100,t,r,vv,4,'put'),'convention':'Spot/F et Strike en %, annuité fixée à 4'}
            elif n=='CDS & hazard':
                h=float(hazard.get())/100; spread=cds_spread(t,r,h); result={**cds_legs(N,t,r,h),'spread bps':spread*10000,'hazard calibré':hazard_from_spread(spread,t,r)}
            else:
                a=delta_hedge(s,k,t,r,vv,steps=12,fee_bps=float(fee.get())); b=delta_hedge(s,k,t,r,vv,steps=252,fee_bps=float(fee.get())); ax.set_axis_on(); ax.hist(a,bins=50,alpha=.5,label='12 rebalances'); ax.hist(b,bins=50,alpha=.5,label='252 rebalances'); ax.legend(); ax.set(xlabel='P&L de hedge par unité'); result={'12':hedge_summary(a),'252':hedge_summary(b)}
            can.draw(); self.write(out,advanced_lesson(n)+'\n\nRÉSULTAT (hypothèses synthétiques)\n'+str(result))
        ttk.Button(row2,text='Calculer',command=lambda:self.action(calc)).pack(side='left')
    def make_risk(self):
        p=self.pages['Risque']; out=self.output(p)
        def calc():
            c=covariance(self.prices); w=min_variance(c); self.write(out,'Minimum variance long-only sur 126 séances (estimation, pas conseil).\n'+pd.Series(w,index=c.columns).to_string()+'\nVolatilité estimée : '+f'{portfolio_vol(w,c):.2%}')
        ttk.Button(p,text='Optimiser minimum variance',command=lambda:self.action(calc)).pack()
    def make_course(self):
        p=self.pages['Cours']; bar=ttk.Frame(p); bar.pack(fill='x'); name=self.choice(bar,[*COURSES,*OPTION_COURSES,*LESSONS]); out=self.output(p)
        def show():self.write(out,advanced_lesson(name.get()) if name.get() in LESSONS else lesson(name.get()))
        ttk.Button(bar,text='Ouvrir la fiche',command=show).pack(side='left'); show()
    def make_author(self):
        p=self.pages['Auteur']; out=self.output(p); self.write(out,'SAMUEL SAINT-AIMÉ\nQuantitative finance | Derivatives | Python\n\nFormation en économie, banque et finance de marché. Expérience en opérations titres et produits dérivés listés.\n\nNorthstar Quant Lab est un projet personnel de recherche, d’apprentissage et d’ingénierie financière.\n\nGitHub : samuelsa34-hub\n\nSource scientifique : Z. Kakushadze et J. A. Serur, 151 Trading Strategies (2018), SSRN 3247865.\n\nJohn C. Hull, Options, Futures, and Other Derivatives, 11e éd. Pearson.\n\nProjet éducatif, aucune garantie de rentabilité.')

def main(): Lab().mainloop()
if __name__=='__main__': main()
