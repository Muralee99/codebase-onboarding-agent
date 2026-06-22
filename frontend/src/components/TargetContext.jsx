import { createContext, useContext, useState } from "react";

const TargetContext = createContext(null);

export function TargetProvider({ children }) {
  const [target, setTargetState] = useState(
    () => localStorage.getItem("target") || ""
  );
  const setTarget = (t) => {
    setTargetState(t);
    localStorage.setItem("target", t);
  };
  return (
    <TargetContext.Provider value={{ target, setTarget }}>
      {children}
    </TargetContext.Provider>
  );
}

export const useTarget = () => useContext(TargetContext);
