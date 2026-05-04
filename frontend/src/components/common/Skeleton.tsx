import React from "react";

interface SkeletonProps {
  type?: "text" | "rect" | "circle";
  width?: string;
  height?: string;
  className?: string;
}

const Skeleton: React.FC<SkeletonProps> = ({
  type = "rect",
  width,
  height,
  className,
}) => {
  const borderRadius = type === "circle" ? "50%" : "6px";

  return (
    <div
      className={`animate-pulse bg-gray-200 ${className}`}
      style={{
        width: width || "100%",
        height: height || "20px",
        borderRadius,
      }}
    />
  );
};

export default Skeleton;
