"""
Disjoint Set Union (DSU) / Union-Find implementation from scratch.

Uses two basic optimizations:
1. Path Compression in find()
2. Union by Size in union()
"""


class DSU:
    """Disjoint Set Union data structure using 0-based vertices (0 to n-1)."""

    def __init__(self, num_vertices):
        if type(num_vertices) != int or num_vertices < 0:
            raise ValueError("num_vertices must be a non-negative integer.")

        self.num_vertices = num_vertices
        self.parent = []
        self.size = []

        # At the start, every vertex is in its own group of size 1
        for i in range(num_vertices):
            self.parent.append(i)
            self.size.append(1)

    def check_vertex(self, vertex):
        """Make sure the vertex number is valid (between 0 and num_vertices - 1)."""
        if type(vertex) != int:
            raise ValueError("Vertex must be an integer.")
        if vertex < 0 or vertex >= self.num_vertices:
            raise ValueError("Vertex is out of bounds.")

    def find(self, vertex):
        """
        Find the root (leader) of the group containing `vertex`.
        Also applies Path Compression so future searches are faster.
        """
        self.check_vertex(vertex)

        # Pass 1: Walk upward until we reach the root (where parent[root] == root)
        root = vertex
        while self.parent[root] != root:
            root = self.parent[root]

        # Pass 2 (Path Compression): Point every node on the path directly to root
        # Example: 0 -> 1 -> 2 becomes 0 -> 2 and 1 -> 2
        current = vertex
        while current != root:
            next_vertex = self.parent[current]
            self.parent[current] = root
            current = next_vertex

        return root

    def union(self, u, v):
        """
        Join the groups of vertex u and vertex v using Union by Size.
        Returns True if they were joined, or False if already in the same group.
        """
        root_u = self.find(u)
        root_v = self.find(v)

        # Already in the same group, so nothing to merge
        if root_u == root_v:
            return False

        # Always attach the smaller tree under the larger tree to keep height small
        if self.size[root_u] < self.size[root_v]:
            temp = root_u
            root_u = root_v
            root_v = temp

        self.parent[root_v] = root_u
        self.size[root_u] = self.size[root_u] + self.size[root_v]
        return True

    def connected(self, u, v):
        """Return True if vertex u and vertex v are in the same group."""
        return self.find(u) == self.find(v)
