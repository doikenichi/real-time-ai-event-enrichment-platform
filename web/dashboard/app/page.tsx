import { LiveServiceStatus } from "@/components/live-service-status";
import styles from "./page.module.css";
import { ServiceStatus } from "@/components/service-status";
import { MONITORED_SERVICES } from "@/lib/services";
import { Suspense } from "react";

export default function Home() {
  return (
    <div className={styles.page}>
      <main className={styles.main}>
        <h1>Watchful</h1>
        <ul>
          {MONITORED_SERVICES.map((service) => (
            <Suspense
              key={service.name}
              fallback={<ServiceStatus name={service.name} state={service.state} />}
            >
              <LiveServiceStatus name={service.name} />
            </Suspense>
          ))}
        </ul>
      </main>
    </div>
  );
}
