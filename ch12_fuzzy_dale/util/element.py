class Element:
    def __init__(self, name: str, mu: float):
        self.name = name
        self.mu = mu

    def __str__(self) -> str:
        """Renders the element name. Drops the membership value if it's 1.0."""
        if self.mu == 1.0:
            return self.name
        return f"{self.name}/{self.mu}"

    def __repr__(self) -> str:
        return f"Element(name='{self.name}', mu={self.mu})"
