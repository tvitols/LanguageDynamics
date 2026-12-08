import queue
import matplotlib.pyplot as plt
import networkx as nx
from graph_tool.all import *
import pyintergraph
import random
import numpy as np
from LingModel.agent import Agent
from typing import Literal

class Network:
    def __init__(self,num_lang = 2, init_type : Literal["snowball","random","single","mixed"] = "snowball"):
        self.gt = gt.collection.ns["physician_trust"]
        self.gt = gt.GraphView(self.gt, directed=False)
        self.gt = gt.Graph(self.gt, prune=True)
        self.nx = pyintergraph.gt2nx(self.gt)

        match init_type:
            case "snowball":
                self.initialize_snowball(num_lang)
            case "random":
                self.initialize_random(num_lang)
            case "single":
                self.initialize_single(num_lang)
            case _:
                raise ValueError(f"Invalid init_type: {init_type}")

        self.nodes = [self.get_agent(node) for node in self.nx.nodes()]


    def initialize_snowball(self, num_lang):
        # Initialize agents with random languages
        seed = [random.randint(0, len(self.nx.nodes()) - 1) for _ in range(num_lang)]
        for i,e in enumerate(seed):
            self.nx.nodes[e]["agent"] = Agent(i)

        queue = seed

        while queue:
            n = queue.pop(0)
            node = self.nx.nodes[n]
            for neighbor in self.nx.neighbors(node):
                if "agent" not in self.nx.nodes[neighbor]:
                    self.nx.nodes[neighbor]["agent"] = Agent(self.get_agent(node).lang)
                    queue.append(neighbor)


    def initialize_random(self, num_lang):
        # Initialize agents with random languages
        for node in self.nx.nodes():
            self.nx.nodes[node]["agent"] = Agent(random.randint(0, num_lang - 1))

    def initialize_single(self, num_lang):
        for i in range(num_lang):
            self.nx.nodes[random.randint(0, len(self.nx.nodes()) - 1)]["agent"] = Agent(i)

    def init_node(self, node, lang):
        self.nx.nodes[node]["agent"] = Agent(lang)
        for neighbor in self.nx.neighbors(node):
            if "agent" not in self.nx.nodes[neighbor]:
                self.nx.nodes[neighbor]["agent"] = Agent(lang)

    def get_edges(self):
        return self.nx.edges()

    def get_nodes(self):
        return self.nx.nodes()

    def get_agent(self, node):
        return self.nx.nodes[node]["agent"]

    def interact(self, node1, node2):
        self.get_agent(node1).interact(self.get_agent(node2))

    def neighbors(self, node):
        return self.nx.neighbors(node)

    def random_node(self):
        return self.nx.nodes()[random.randint(0, len(self.nx.nodes()) - 1)]

    def draw_graph(self):
        pos = nx.spring_layout(self.nx)
        nx.draw(self.nx, pos, with_labels=True, node_color=[agent.lang for agent in self.nodes])
