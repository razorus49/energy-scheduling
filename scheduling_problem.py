import pyomo.environ as pyomo
import matplotlib.pyplot as plt 
import pandas as pd 

df = pd.read_csv("scheduling.csv").set_index("hour")

price_schedule = df["price"].to_dict()
charge_schedule = df["charge"].to_dict()


plt.plot(range(12), [price_schedule[i] for i in range(12)], label="Market Price")
plt.plot(range(12), [charge_schedule[i] for i in range(12)], label="Charge Energy")
plt.xlabel("Time")
plt.ylabel("Normalized value")
plt.legend()
plt.show()


model = pyomo.ConcreteModel()

# Parameters and constant information
# number of time steps
model.nt = pyomo.Param(initialize=len(price_schedule), domain=pyomo.Integers)
# set of time steps
model.T = pyomo.Set(initialize=range(model.nt()))
# sales price at each time step
model.price = pyomo.Param(model.T, initialize=price_schedule) #model.T is time domain/set
#power added form charging at each tim estep
model.charge = pyomo.Param(model.T, initialize=charge_schedule)
#initial/max storage inventory
model.S0 = pyomo.Param(initialize=500.)
#max instantaneous power
model.wmax = pyomo.Param(initialize = 150.)

#variables
model.w = pyomo.Var(model.T, domain=pyomo.NonNegativeReals)
model.s = pyomo.Var(model.T, domain=pyomo.NonNegativeReals)


def objective_func(model):
    return sum([model.w[t]*model.price[t] for t in model.T])
model.objective = pyomo.Objective(rule = objective_func, sense = pyomo.maximize)


def constr_store_capacity(model, t):
    return model.s[t] <= model.S0
model.constr_store_capacity = pyomo.Constraint(model.T, rule = constr_store_capacity)

def constr_power(model, t):
    return model.w[t] <= model.wmax 
model.constr_power = pyomo.Constraint(model.T, rule = constr_power)

def constr_store_balance(model, t):
    if t == 0:
        #init inventory at time 0 
        return model.s[t] == model.S0 - model.w[t] + model.charge[t] * model.S0
    else:
        return model.s[t] == model.s[t-1] - model.w[t] + model.charge[t] * model.S0
model.constr_store_balance = pyomo.Constraint(model.T, rule = constr_store_balance)


solver = pyomo.SolverFactory('gurobi')
results = solver.solve(model, keepfiles = True, logfile = "solve.log")

print(model.display())
print(f"time\tprice\tpower\tstorage")
for t in model.T:
    print(f"{t}\t{model.price[t]:.2f}\t{model.w[t]():>5.1f}\t{model.s[t]():>5.1f}")


ax1 = plt.gca()
ax1.bar(range(model.nt()), [model.w[t]() for t in model.T], label="power sold")
ax1.set_ylabel("Power")
ax1.set_xlabel("Time")

ax2 = ax1.twinx()
ax2.plot(range(model.nt()), [model.s[t]()/model.S0 for t in model.T], label="storage", color='red', marker='o')
ax2.plot(range(model.nt()), [model.price[t] for t in model.T], label="price", color='gray', marker='o')
ax2.set_ylabel("Price & Storage")

h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax2.legend(h1 + h2, l1 + l2, loc="upper left")
plt.show()