import styles from "./page.module.css";
import { ServiceStatus } from "@/components/service-status";
import { MONITORED_SERVICES } from "@/lib/services";

export default function Home() {
  return (
    <div className={styles.page}>
      <main className={styles.main}>
        <h1>Watchful</h1>
        <ul>
          {MONITORED_SERVICES.map((service) => (
            <ServiceStatus key={service.name} name={service.name} state={service.state} />
          ))}
        </ul>
      </main>
    </div>
  );
}
