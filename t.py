import schemdraw
import schemdraw.elements as elm
from PySpice.Spice.Parser import SpiceParser

# Read the string content from the StringIO object before passing it
parser = SpiceParser(path="circuit.cir")
circuit = parser.build_circuit(ground=0)

print(circuit)


def draw_series_circuit_from_pyspice(circuit, filename="out.png"):
    """
    Draws a simple series circuit from a PySpice netlist automatically.
    This function assumes a single loop circuit.
    """
    if not circuit.elements:
        print("Circuit is empty. Nothing to draw.")
        return

    with schemdraw.Drawing() as d:
        source = None
        for element in circuit.elements:
            print(element.name)
            if element.name.startswith('Vs'):
                source = element
                break

        if not source:
            print("No voltage source found to start the drawing.")
            return

        d += elm.SourceV().up().label(f'{source.name}')
        current_node = source.nodes[0]

        d.push()
        d.move(d.here.x-1, 0)

        d += elm.Ground().right()
        d.pop()
        try:
            d.move_to(d.here)
        except:
            d.move(d.here.x, -d.here.y)
        d += elm.Line().right()

        components_to_draw = [e for e in circuit.elements if e != source]
        print(components_to_draw)

        for element in components_to_draw:
            print(element)

            if current_node == element.nodes[0]:
                next_node = element.nodes[1]
            elif current_node == element.nodes[1]:
                next_node = element.nodes[0]
            else:
                continue

            if element.name.startswith('R'):
                d += elm.Resistor().right().label(f'{element.name}\n{element.resistance}')
            elif element.name.startswith('C'):
                d += elm.Capacitor().right().label(f'{element.name}\n{element.capacitance_expression}')
            elif element.name.startswith('L'):
                d += elm.Inductor().right().label(f'{element.name}\n{element.value}')
            elif element.name.startswith('D'):
                d += elm.Diode().right().label(f'{element.name} {element.model}')

            current_node = next_node

        d.move(d.here)
        d.draw()
        d.save(filename)


# Step 2: Call the drawing function with the parsed circuit object
draw_series_circuit_from_pyspice(circuit)