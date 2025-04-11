class Node:
    def __init__(self, val=0):
        self.val = val
        self.left = None
        self.right = None

    def insert(self, data):
        if data < self.val:
            if self.left is None:
                self.left = Node(data)
            else:
                self.left.insert(data)
        elif data > self.val:
            if self.right is None:
                self.right = Node(data)
            else:
                self.right.insert(data)
       

    def search(self, target):
        if self.val == target:
            return True
        elif target < self.val and self.left:
            return self.left.search(target)
        elif target > self.val and self.right:
            return self.right.search(target)
        return False


# Create the root node
b1 = Node(10)
b1.insert(20)
b1.insert(5)

# Search for a value
print(b1.search(5))  # Output: True
