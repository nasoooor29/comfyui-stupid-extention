import { useQuery } from "@tanstack/react-query";
import { Badge, Slider, Splitter } from "antd";
import { getSettings } from "extentions/settings";
import React from "react";
import { orpc } from "router";

function Page() {
  const settings = getSettings();
  const [imgWidth, setImgWidth] = React.useState(200);
  const [amount, setAmount] = React.useState(
    settings.numberOfLatestImagesToShow,
  );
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
          <Badge key={dir} count={dir} />
        ))}
      </h3>
      <div>
        <h3 className="font-bold mb-4">Settings</h3>
        <div className="flex items-center gap-4 mb-4">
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
        <div className="flex items-center gap-4 mb-4">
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
        <div className="space-y-4">
          {Object.entries(latest.data.latest_files).map(([path, files]) => (
            <div key={path}>
              <h3 className="text-md font-semibold">{path}</h3>
              <div className="flex flex-wrap gap-2 mt-2">
                {files.map((file) => (
                  <div
                    key={file}
                    className="border border-gray-700 rounded p-2"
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
