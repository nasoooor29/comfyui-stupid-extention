import { useQuery } from "@tanstack/react-query";
import { Badge, Slider, Splitter } from "antd";
import { getSettings } from "extentions/settings";
import React from "react";
import { client, orpc } from "router";

function Page() {
  const settings = getSettings();
  const [imgWidth, setImgWidth] = React.useState(100);
  const [amount, setAmount] = React.useState(2);
  const latest = useQuery(
    orpc.latest.get.queryOptions({
      input: {
        query: {
          paths: settings.dirsToGetLastOutputsFrom,
          amount: amount,
        },
      },
    }),
  );
  return (
    <div>
      <h2 className="text-lg font-bold mb-4">Latest Outputs</h2>
      <h3 className="font-bold mb-4">
        Showing latest {amount} images from selected directories:
        <Splitter />
        {settings.dirsToGetLastOutputsFrom.split(",").map((dir) => (
          <Badge
            key={dir}
            count={dir}
            onClick={async () => {
              console.log(`Opening directory: ${dir}`);
              await client.latest.openDir({ params: { dir_path: dir } });
            }}
          />
        ))}
      </h3>
      <div>
        <h3 className="font-bold mb-4">Settings</h3>
        <div className="flex items-center gap-4">
          <span>Image Width:</span>
          <Slider
            min={100}
            max={500}
            value={imgWidth}
            onChange={setImgWidth}
            className="flex-1"
          />
          <span>{imgWidth}px</span>
        </div>
        <div className="flex items-center gap-4">
          <span>Amount:</span>
          <Slider
            min={1}
            max={10}
            value={amount}
            onChange={setAmount}
            className="flex-1"
          />
          <span>{amount}</span>
        </div>
      </div>

      {latest.isLoading ? (
        <p>Loading...</p>
      ) : latest.error ? (
        <p>Error loading latest outputs</p>
      ) : latest.data ? (
        <div className="flex flex-wrap gap-4">
          {Object.entries(latest.data.latest_files).map(([path, files]) => (
            <div key={path} className="flex flex-col gap-2">
              <h3
                className="text-sm font-semibold"
                onClick={async () => {
                  console.log(`Opening directory: ${path}`);
                  const firstFile = files[0];
                  // assuming the first file is "someDirWithSlashes/img.png" and we want to open "someDirWithSlashes"
                  // we can just remove the last part after the last slash to get the directory path
                  const dirPath = firstFile
                    .split(/[\\/]/)
                    .slice(0, -1)
                    .join("/");
                  await client.latest.openDir({
                    params: { dir_path: dirPath },
                  });
                }}
              >
                {path}
              </h3>
              <div className="flex flex-wrap gap-2">
                {files.map((file) => (
                  <div
                    key={file}
                    className="border border-gray-700 rounded p-1"
                  >
                    <img
                      src={`/stupid/img/${file}`}
                      alt={file}
                      style={{ width: imgWidth, height: "auto" }}
                      className="object-contain"
                    />
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      ) : null}
    </div>
  );
}

export default Page;
