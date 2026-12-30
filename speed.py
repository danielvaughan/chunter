"""speed.py: how long a piece takes, in the simulator, with the telly holding up memory the way a real 128 does. Run make.py chunter.npz first.
The go it times is "The moon", dice 555, ordinary, from the first piece to the 25th."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from sim import Machine
m=Machine();m.go("The moon",555,1);T=[m.to("picked") for _ in range(25)];t=(T[-1]-T[0])/24;print(f"the first Chunter: {t:,.0f} T-states a piece, {t/3546900:.3f} seconds")
