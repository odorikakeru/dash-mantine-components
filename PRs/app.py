import json

from dash import Dash, Input, Output, State, _dash_renderer

import dash_mantine_components as dmc

_dash_renderer._set_react_version('19.2.4')
app = Dash(__name__)


def pane(label, color):
    return dmc.Center(label, h="100%", bg=color, c="white")


def section(title, description, component):
    return dmc.Stack(
        [
            dmc.Title(title, order=3),
            dmc.Text(description, c="dimmed", size="sm"),
            component,
        ],
        gap="xs",
    )


app.layout = dmc.MantineProvider(
    dmc.Container(
        [
            dmc.Title("Splitter", order=1),
            dmc.Text(
                "Resize panes by dragging the separator or using the arrow keys "
                "while a separator is focused.",
                c="dimmed",
            ),
            dmc.Stack(
                [
                    section(
                        "Two panes",
                        "A basic horizontal splitter using flexible pane sizes.",
                        dmc.Splitter(
                            [
                                dmc.SplitterPane(
                                    pane("Navigation", "blue.7"), defaultSize=30
                                ),
                                dmc.SplitterPane(
                                    pane("Main content", "teal.7"), defaultSize=70
                                ),
                            ],
                            h=180,
                        ),
                    ),
                    section(
                        "Fixed sidebar",
                        "The sidebar starts at 240px; the remaining pane uses flexible space.",
                        dmc.Splitter(
                            [
                                dmc.SplitterPane(
                                    pane("Sidebar", "indigo.7"),
                                    defaultSize="240px",
                                    min="160px",
                                    max="50%",
                                ),
                                dmc.SplitterPane(
                                    pane("Flexible content", "cyan.7"),
                                    defaultSize=100,
                                ),
                            ],
                            h=180,
                        ),
                    ),
                    section(
                        "Vertical and three-pane layouts",
                        "Use orientation='vertical' or add any number of panes.",
                        dmc.Group(
                            [
                                dmc.Splitter(
                                    [
                                        dmc.SplitterPane(
                                            pane("Top", "violet.7"),
                                            defaultSize=30,
                                        ),
                                        dmc.SplitterPane(
                                            pane("Middle", "grape.7"),
                                            defaultSize=40,
                                        ),
                                        dmc.SplitterPane(
                                            pane("Bottom", "pink.7"),
                                            defaultSize=30,
                                        ),
                                    ],
                                    orientation="vertical",
                                    h=220,
                                    style={"flex": 1},
                                ),
                                dmc.Splitter(
                                    [
                                        dmc.SplitterPane(
                                            pane("A", "orange.7"), defaultSize=25
                                        ),
                                        dmc.SplitterPane(
                                            pane("B", "yellow.7"), defaultSize=50
                                        ),
                                        dmc.SplitterPane(
                                            pane("C", "lime.7"), defaultSize=25
                                        ),
                                    ],
                                    h=220,
                                    style={"flex": 2},
                                ),
                            ],
                            align="stretch",
                            wrap="nowrap",
                        ),
                    ),
                    section(
                        "Nested splitters",
                        "Nested splitters belong inside a SplitterPane and can resize independently.",
                        dmc.Splitter(
                            [
                                dmc.SplitterPane(
                                    pane("Navigation", "blue.7"), defaultSize=25
                                ),
                                dmc.SplitterPane(
                                    dmc.Splitter(
                                        [
                                            dmc.SplitterPane(
                                                pane("Editor", "teal.7"),
                                                defaultSize=70,
                                            ),
                                            dmc.SplitterPane(
                                                pane("Preview", "gray.7"),
                                                defaultSize=30,
                                            ),
                                        ],
                                        orientation="vertical",
                                        h="100%",
                                    ),
                                    defaultSize=75,
                                ),
                            ],
                            h=320,
                        ),
                    ),
                    section(
                        "Controlled and persistent sizes",
                        "sizes is available to Dash callbacks and is persisted locally.",
                        dmc.Stack(
                            [
                                dmc.Splitter(
                                    [
                                        dmc.SplitterPane(
                                            pane("Collapsible sidebar", "indigo.7"),
                                            defaultSize=30,
                                            min=20,
                                            collapsible=True,
                                        ),
                                        dmc.SplitterPane(
                                            pane("Content", "cyan.7"),
                                            defaultSize=70,
                                            min=30,
                                        ),
                                    ],
                                    id="demo-splitter",
                                    collapsed=[],
                                    sizes=[30, 70],
                                    persistence=True,
                                    persistence_type="local",
                                    step=5,
                                    h=220,
                                ),
                                dmc.Group(
                                    [
                                        dmc.Button(
                                            "Reset 30 / 70",
                                            id="reset-sizes",
                                            variant="light",
                                        ),
                                        dmc.Button(
                                            "Toggle sidebar",
                                            id="toggle-sidebar",
                                            variant="outline",
                                        ),
                                        dmc.Code(
                                            id="current-sizes",
                                            children="sizes: [30, 70]",
                                        ),
                                    ],
                                ),
                            ]
                        ),
                    ),
                ],
                gap="xl",
                my="xl",
            ),
        ],
        size="lg",
    )
)


@app.callback(
    Output("demo-splitter", "sizes"),
    Input("reset-sizes", "n_clicks"),
    prevent_initial_call=True,
)
def reset_sizes(n_clicks):
    return [30, 70]


@app.callback(
    Output("demo-splitter", "collapsed"),
    Input("toggle-sidebar", "n_clicks"),
    State("demo-splitter", "collapsed"),
    prevent_initial_call=True,
)
def toggle_sidebar(n_clicks, collapsed):
    return [] if 0 in collapsed else [0]


@app.callback(
    Output("current-sizes", "children"),
    Input("demo-splitter", "sizes"),
)
def display_sizes(sizes):
    return f"sizes: {json.dumps(sizes)}"


if __name__ == "__main__":
    app.run(debug=True)
