import numpy as np
import random
from typing import Literal

from typing_extensions import LiteralString

from LingModel.network import Network

from gi.repository import Gtk, Gdk, GdkPixbuf, GObject, GLib
import graph_tool.all as gt
import os
import sys

class Model:
    def __init__(self, num_lang = 2, init_type : Literal["snowball","random","single","mixed"] = "snowball"):
        self.network = Network(num_lang, init_type)

    def step(self):
        for node in self.network.get_nodes():
            for i in np.random.choice(list(self.network.neighbors(node)), size=(random.randint(1, 3),)):
                self.network.interact(node, np.random.choice(list(self.network.neighbors(node))))

        global do_draw
        if do_draw:
            global count
            global win
            global max_count

        # The following will force the re-drawing of the graph, and issue a
            # re-drawing of the GTK window.
            win.graph.regenerate_surface()
            win.graph.queue_draw()

            # if doing an offscreen animation, dump frame to disk

            pixbuf = win.get_pixbuf()
            pixbuf.savev(r'./frames/sirs%06d.png' % count, 'png', [], [])
            if count > max_count:
                sys.exit(0)
            count += 1

            # We need to return True so that the main loop will call this function more
            # than once.

        return True

    def run(self, steps, draw=False):

        global do_draw
        do_draw = draw

        if do_draw:

            global max_count
            max_count = steps
            if not os.path.exists("./frames"):
                os.mkdir("./frames")

            pos = self.network.gt.vp["pos"]
            state = self.network.gt.new_vertex_property("vector<double>")
            for i,v in enumerate(self.network.gt.vertices()):
                state[v] = self.network.get_agent(i).color()

            global count
            count = 0
            global win
            win = Gtk.OffscreenWindow()
            win.set_default_size(500, 400)
            win.graph = gt.GraphWidget(self.network.gt, pos,
                                    edge_color=[0.6, 0.6, 0.6, 1],
                                    vertex_fill_color=state,
            )
            win.add(win.graph)

            # Bind the function above as an 'idle' callback.
            cid = GLib.idle_add(self.step)

            # We will give the user the ability to stop the program by closing the window.
            win.connect("delete_event", Gtk.main_quit)

            # Actually show the window, and start the main loop.
            win.show_all()
            Gtk.main()

        else:
            for i in range(steps):
                self.step()
