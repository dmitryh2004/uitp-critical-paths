start_node_name = "__START__"
finish_node_name = "__FINISH__"
graphviz_start_template = """{{name}} [label=<<table border="1" cellspacing="0" cellpadding="4"><tr><td>Start</td></tr></table>>];\n"""
graphviz_finish_template = """{{name}} [label=<<table border="1" cellspacing="0" cellpadding="4"><tr><td>Finish</td></tr></table>>];\n"""
graphviz_table_template = """{{name}} [label=<
    <table border="1" {{color}} cellspacing="0" cellpadding="4">
      <tr>
        <td><font color="blue">{{early_start}}</font></td><td><b>{{days}}</b></td><td><font color="blue">{{early_finish}}</font></td>
      </tr>
      <tr>
        <td colspan="3" align="center">{{name}}</td>
      </tr>
      <tr>
        <td><font color="red">{{late_start}}</font></td><td><font color="green"><b>{{reserve}}</b></font></td><td><font color="red">{{late_finish}}</font></td>
      </tr>
    </table>
  >];\n"""


class Node:
    def __init__(self, name, days):
        self.name = name
        self.days = int(days)
        self.parents = []
        self.childs = []
        self.early_start = None
        self.early_finish = None
        self.late_start = None
        self.late_finish = None
        self.reserve = None

    def add_parent(self, parent):
        self.parents.append(parent)

    def add_child(self, child):
        self.childs.append(child)

    def set_early_dates(self):
        if len(self.parents) == 0:
            self.early_start = 0
            self.early_finish = self.days
        else:
            for p in self.parents:
                p.set_early_dates()

            max_early_finish = max([p.early_finish for p in self.parents])
            self.early_start = max_early_finish
            self.early_finish = self.early_start + self.days

    def set_late_dates(self):
        if len(self.childs) == 0:
            self.late_finish = self.early_finish
            self.late_start = self.early_start
        else:
            for c in self.childs:
                c.set_late_dates()

            min_late_start = min([c.late_start for c in self.childs])
            self.late_finish = min_late_start
            self.late_start = self.late_finish - self.days

    def calculate_reserve(self):
        self.reserve = self.late_finish - self.early_finish


def build_graph(nodes: list[Node], relations: list[list[str]]):
    output = """digraph G {\nnode [shape=plaintext];\n"""
    for node in nodes:
        if node.name == start_node_name:
            node_str = graphviz_start_template.replace("{{name}}", node.name)
        elif node.name == finish_node_name:
            node_str = graphviz_finish_template.replace("{{name}}", node.name)
        else:
            node_str = graphviz_table_template.\
                replace("{{name}}", node.name).\
                replace("{{early_start}}", str(node.early_start)).\
                replace("{{early_finish}}", str(node.early_finish)).\
                replace("{{days}}", str(node.days)).\
                replace("{{late_start}}", str(node.late_start)).\
                replace("{{late_finish}}", str(node.late_finish)).\
                replace("{{reserve}}", str(node.reserve)).\
                replace("{{color}}", "" if node.reserve > 0 else "color=\"orange\"")

        output += node_str

    for relation in relations:
        output += f"{relation[0]} -> {relation[1]};\n"

    output += "}"

    with open("output.txt", "w") as output_file:
        output_file.write(output)


if __name__ == "__main__":
    try:
        with open("vertices.txt") as vertices_file:
            vertices = [line.split() for line in vertices_file.readlines()]
            for i, vertice in enumerate(vertices, 1):
                if len(vertice) != 2 or not vertice[1].isdigit():
                    raise ValueError(f"Error in vertices file. Edit vertices.txt and retry\nUnprocessed entry (line {i}): {vertice}")

        nodes = [Node(vertice[0], vertice[1]) for vertice in vertices]
        nodes.append(Node(start_node_name, 0))
        nodes.append(Node(finish_node_name, 0))

        nodes_dict = dict()
        for node in nodes:
            nodes_dict[node.name] = node

        with open("relations.txt") as relations_file:
            relations = [line.split() for line in relations_file.readlines()]

            for i, relation in enumerate(relations, 1):
                if relation[0] not in nodes_dict:
                    raise ValueError(f"Error in relations file (line {i}): task \"{relation[0]}\" not found in vertices.txt")
                if relation[1] not in nodes_dict:
                    raise ValueError(f"Error in relations file (line {i}): task \"{relation[1]}\" not found in vertices.txt")
                nodes_dict[relation[0]].add_child(nodes_dict[relation[1]])
                nodes_dict[relation[1]].add_parent(nodes_dict[relation[0]])

        # check nodes
        for node in nodes:
            problem1 = (len(node.parents) == 0 and node.name != start_node_name)
            problem2 = (len(node.parents) != 0 and node.name == start_node_name)
            problem3 = (len(node.childs) == 0 and node.name != finish_node_name)
            problem4 = (len(node.childs) != 0 and node.name == finish_node_name)
            problem = problem1 or problem2 or problem3 or problem4

            if problem:
                if problem1:
                    problem_text = f"Task \"{node.name}\" has no previous tasks."
                elif problem2:
                    problem_text = f"Start has previous tasks."
                elif problem3:
                    problem_text = f"Task \"{node.name}\" has no next tasks."
                else:
                    problem_text = f"Finish has next tasks."
                raise ValueError(f"Error in relations file. Edit relations.txt and retry\n{problem_text}")

        start_node = nodes_dict[start_node_name]
        finish_node = nodes_dict[finish_node_name]

        finish_node.set_early_dates()
        start_node.set_late_dates()

        for node in nodes:
            node.calculate_reserve()

        build_graph(nodes, relations)
        print("Graph code saved at output.txt")
    except Exception as e:
        print(f"Error: {e}")
