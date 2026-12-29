import pcbnew as k,json,sys
b=k.LoadBoard(sys.argv[1])
d={f.GetReference():[[p.GetNumber(),round(k.ToMM(p.GetPosition().x),4),round(k.ToMM(p.GetPosition().y),4),p.GetNetname()] for p in f.Pads()] for f in b.GetFootprints()}
json.dump(d,open('pads.json','w'))
