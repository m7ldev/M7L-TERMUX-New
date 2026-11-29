import sys,ast,re,json,collections
sys.argv=['x']
exec(open('/home/claude/gen_kit.py').read().split("if __name__ == \"__main__\":")[0])
UIF={'banner','ask','askn','kv','ok','err','info','print','choose','num','loop','save_note','flag','add'}
def uistrs(code):
    out=set(); chooseopts=set()
    tree=ast.parse(code)
    def grab(node):
        if isinstance(node,ast.Constant) and isinstance(node.value,str): out.add(node.value)
        elif isinstance(node,ast.JoinedStr):
            for v in node.values:
                if isinstance(v,ast.Constant): out.add(v.value)
                elif isinstance(v,ast.FormattedValue): grab(v.value)
        elif isinstance(node,(ast.BinOp,)): grab(node.left); grab(node.right)
        elif isinstance(node,ast.IfExp): grab(node.body); grab(node.orelse)
        elif isinstance(node,(ast.Tuple,ast.List)):
            for e in node.elts: grab(e)
    for n in ast.walk(tree):
        if isinstance(n,ast.Call):
            fn=n.func.id if isinstance(n.func,ast.Name) else (n.func.attr if isinstance(n.func,ast.Attribute) else '')
            if fn in UIF:
                for a in n.args[:2 if fn in('kv','choose') else 1]:
                    if fn=='choose' and a is n.args[1] if len(n.args)>1 else False:
                        if isinstance(a,ast.List):
                            for e in a.elts:
                                if isinstance(e,ast.Constant): chooseopts.add(e.value)
                    else: grab(a)
                if fn=='kv' and len(n.args)>1: pass
        if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('FIELDS','ITEM_FIELDS','INPUTS','OUTPUTS'):
            v=ast.literal_eval(n.value)
            for t in v:
                if n.targets[0].id=='INPUTS': out.add(t[1])
                else: out.add(t[0])
    return out,chooseopts
allS=collections.Counter(); allC=set()
for k,c in TOOLS.items():
    try: o,ch=uistrs(c)
    except Exception as e: print('ERR',k,e); continue
    for s in o: allS[s]+=1
    allC|=ch
keep=sorted(s for s in allS if re.search(r'[A-Za-z]{2}',s) and not re.match(r'^(https?://|/|\\x1b|\033)',s))
print(len(keep), len(allC))
json.dump({'ui':keep,'choose':sorted(allC)},open('/tmp/ui2.json','w'),ensure_ascii=False,indent=0)
