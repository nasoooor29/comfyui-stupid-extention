import React from "react";
import { Button, Flex } from "antd";

function Page() {
  const [count, setCount] = React.useState(0);
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Hello, World!</h1>
      <p>Count: {count}</p>

      <div className="w-full flex gap-2">
        <Button className="flex-1" onClick={() => setCount((c) => c + 1)}>
          Increment
        </Button>
        <Button className="flex-1" onClick={() => setCount((c) => c - 1)}>
          Decrement
        </Button>
      </div>
    </div>
  );
}

export default Page;
