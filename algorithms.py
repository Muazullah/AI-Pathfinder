from collections import deque
import heapq


def _neighbors(grid, node):
    """Return valid 4-directional neighbors of node."""
    r, c = node
    rows, cols = grid.shape
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
            yield (nr, nc)


# ── BFS ─────────────────────────────────────────────────────────────────────
def bfs(grid, start, end):
    queue   = deque([start])
    visited = {start}
    parent  = {start: None}
    order   = []

    while queue:
        node = queue.popleft()
        order.append(node)
        if node == end:
            break
        for nb in _neighbors(grid, node):
            if nb not in visited:
                visited.add(nb)
                parent[nb] = node
                queue.append(nb)

    return parent, order


# ── DFS ─────────────────────────────────────────────────────────────────────
# Fix: mark visited on POP, not push — so the path recorded is the one
# actually traversed, and nodes reachable via multiple routes get the
# correct parent from the branch DFS actually explores.
def dfs(grid, start, end):
    stack   = [start]
    visited = set()
    parent  = {start: None}
    order   = []

    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        order.append(node)
        if node == end:
            break
        for nb in _neighbors(grid, node):
            if nb not in visited:
                parent[nb] = node
                stack.append(nb)

    return parent, order


# ── Dijkstra ─────────────────────────────────────────────────────────────────
# Fix: added closed set so stale priority-queue entries are skipped.
def dijkstra(grid, start, end):
    dist    = {start: 0}
    parent  = {start: None}
    pq      = [(0, start)]
    closed  = set()
    order   = []

    while pq:
        cost, node = heapq.heappop(pq)
        if node in closed:
            continue
        closed.add(node)
        order.append(node)
        if node == end:
            break
        for nb in _neighbors(grid, node):
            new_cost = cost + 1
            if nb not in dist or new_cost < dist[nb]:
                dist[nb]   = new_cost
                parent[nb] = node
                heapq.heappush(pq, (new_cost, nb))

    return parent, order


# ── A* ───────────────────────────────────────────────────────────────────────
# Fix: added closed set so finalized nodes aren't re-expanded via stale entries.
def astar(grid, start, end):
    def h(node):
        return abs(node[0] - end[0]) + abs(node[1] - end[1])

    g       = {start: 0}
    parent  = {start: None}
    pq      = [(h(start), start)]
    closed  = set()
    order   = []

    while pq:
        _, node = heapq.heappop(pq)
        if node in closed:
            continue
        closed.add(node)
        order.append(node)
        if node == end:
            break
        for nb in _neighbors(grid, node):
            new_g = g[node] + 1
            if nb not in g or new_g < g[nb]:
                g[nb]      = new_g
                parent[nb] = node
                heapq.heappush(pq, (new_g + h(nb), nb))

    return parent, order


# ── Greedy Best-First ────────────────────────────────────────────────────────
def greedy(grid, start, end):
    def h(node):
        return abs(node[0] - end[0]) + abs(node[1] - end[1])

    pq      = [(h(start), start)]
    visited = {start}
    parent  = {start: None}
    order   = []

    while pq:
        _, node = heapq.heappop(pq)
        order.append(node)
        if node == end:
            break
        for nb in _neighbors(grid, node):
            if nb not in visited:
                visited.add(nb)
                parent[nb] = node
                heapq.heappush(pq, (h(nb), nb))

    return parent, order


# ── Bidirectional BFS ────────────────────────────────────────────────────────
# Fix: break out of the OUTER while loop (not just the inner for-loop) once
# the two frontiers meet, preventing corruption of p1/p2 after meeting.
def bidirectional_bfs(grid, start, end):
    if start == end:
        return {start: None}, [start]

    q1, q2   = deque([start]), deque([end])
    v1, v2   = {start: None}, {end: None}
    order    = []
    meeting  = None

    while q1 and q2:
        # Expand forward frontier
        node = q1.popleft()
        order.append(node)
        for nb in _neighbors(grid, node):
            if nb not in v1:
                v1[nb] = node
                q1.append(nb)
            if nb in v2:
                meeting = nb
                break
        if meeting:
            break

        # Expand backward frontier
        node = q2.popleft()
        order.append(node)
        for nb in _neighbors(grid, node):
            if nb not in v2:
                v2[nb] = node
                q2.append(nb)
            if nb in v1:
                meeting = nb
                break
        if meeting:
            break

    if meeting is None:
        return {}, order

    # Reconstruct: stitch forward path (start→meeting) + backward (meeting→end)
    parent = {}

    node = meeting
    while node is not None:
        parent[node] = v1[node]
        node = v1[node]

    node = v2[meeting]
    prev = meeting
    while node is not None:
        parent[node] = prev
        prev = node
        node = v2[node]

    return parent, order