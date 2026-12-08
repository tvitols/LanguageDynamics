import numpy as np
import random
import math
import networkx as nx

class Agent:
    def __init__(self, node, v=None):

        match v:

            case 0:
                self.vocab : dict[tuple[int], list[tuple[float, float]]] = {tuple(np.random.choice([0, 1], size=(8,))): [(1.0,0.0) for _ in range(random.randint(1, 10))] for _ in range(int((random.normalvariate(0,1)+1)*64))}
                self.profeciency : list[float] = [1, 0]
                self.lang = 0
            case 1:
                self.vocab  = {tuple(np.random.choice([0, 1], size=(8,))): [(0.0,1.0)] for _ in range(int((random.normalvariate(0,1)+1)*64))}
                self.profeciency = [0, 1]
                self.lang = 1
            case 2:
                self.vocab  = {tuple(np.random.choice([0, 1], size=(8,))): [(random.random(), random.random()) for _ in range(random.randint(1,10))] for _ in range(int((random.normalvariate(0,1)+1)*64))}
                self.update_proficiency()
                self.lang = self.profeciency.index(max(self.profeciency))
            case _:
                self.vocab  = {tuple(np.random.choice([0, 1], size=(8,))): [] for _ in range(int((random.normalvariate(0,1)+1)*64))}
                self.lang = None
                self.profeciency = [0, 0]

        self.prestige = math.exp(-(1/(math.exp((node["community"]+node["patients"]+node["proximity"]+nx.degree(node))/8)-1)))


    def update_proficiency(self):
        self.profeciency = [sum([i[0] for x in self.vocab.values() for i in x])/sum([len(x) for x in self.vocab.values()]), sum([i[1] for x in self.vocab.values() for i in x])/sum([len(x) for x in self.vocab.values()])]


    def color(self):
        return (0.0, self.profeciency[0], self.profeciency[1])

    def get_proficiency(self):
        return self.profeciency

    def get_proficiency_dist(self):
        return [(sum([i[0] for i in x])/len(x),sum(i[1] for i in x)/len(x)) for x in self.vocab.values()]

    def forget(self):
        if random.random() < 0.1:
            meaning = random.choice(list(self.vocab.keys()))
            while len(self.vocab[meaning]) == 0:
                meaning = random.choice(list(self.vocab.keys()))

            self.vocab[meaning].pop(0)
            self.update_proficiency()


    def prompt(self) -> tuple[tuple[int],tuple[float, float]]:
        meaning = random.choice(list(self.vocab.keys()))
        if len(self.vocab[meaning]) == 0:
            return (meaning, (0.0, 0.0))
        return (meaning, random.choice(self.vocab[meaning]))

    @staticmethod
    def prob_take(difference: float,comprehension: float):
        return (comprehension**(3-difference))*((0.7/(1+math.exp(1-(5*difference))))+0.2)

    @staticmethod
    def sig(x,s,m,p):
        return -(1/((x-3)*s*math.sqrt(2*math.pi)))*math.exp(-((math.log(x+p)-(m**2))/(2*(s**2))))

    @staticmethod
    def prob_pidgin(difference: float,comprehension: float):
        return (Agent.sig(difference,0.14,0,1)*Agent.sig(comprehension,0.24,0,0.55))+(0.8*Agent.sig(difference,0.21,1.03,1)*Agent.sig(comprehension,0.24,0,1))

    def match(self,prompt):
        return [sum([x[0] for x in self.vocab[prompt[0]]])/len(self.vocab[prompt[0]]), sum([x[1] for x in self.vocab[prompt[0]]])/len(self.vocab[prompt[0]])]

    def pidginize(self, other, prompt):
        self_avg = self.match(prompt)
        other_avg = other.match(prompt)

        new_meaning = ((self_avg[0]+other_avg[0])/2, (self_avg[1]+other_avg[1])/2)
        self.vocab[prompt[0]].append(new_meaning)
        other.vocab[prompt[0]].append(new_meaning)

    @staticmethod
    def my_max(obj) -> float:
        return max(obj)

    def interact(self, other):
        prompt : tuple[tuple[int],tuple[float, float]] = other.prompt()
        if prompt[1] in self.vocab[prompt[0]]:
            return
        elif prompt[0] not in self.vocab:
            self.vocab[prompt[0]] = [prompt[1]]
            self.update_proficiency()
        else:
            comprehension : float = Agent.my_max([self.match(prompt),1 - (sum([x*(1-y) for x,y in zip(prompt[1], self.profeciency)])/2)])
            prestige_diff = other.prestige - self.prestige

            if random.random < Agent.prob_take(prestige_diff, comprehension):
                self.vocab[prompt[0]].append(prompt[1])
                self.update_proficiency()
            elif random.random < Agent.prob_pidgin(prestige_diff, comprehension):
                self.pidginize(other, prompt)
                self.update_proficiency()
                other.update_proficiency()
        return
