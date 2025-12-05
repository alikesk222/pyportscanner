"""
Yaygın port ve servis tanımlamaları
"""

# Yaygın portlar ve servis isimleri
COMMON_PORTS = {
    # System Ports (0-1023)
    20: "ftp-data",
    21: "ftp",
    22: "ssh",
    23: "telnet",
    25: "smtp",
    53: "dns",
    67: "dhcp-server",
    68: "dhcp-client",
    69: "tftp",
    80: "http",
    110: "pop3",
    111: "rpcbind",
    119: "nntp",
    123: "ntp",
    135: "msrpc",
    137: "netbios-ns",
    138: "netbios-dgm",
    139: "netbios-ssn",
    143: "imap",
    161: "snmp",
    162: "snmptrap",
    179: "bgp",
    194: "irc",
    389: "ldap",
    443: "https",
    445: "microsoft-ds",
    464: "kpasswd",
    465: "smtps",
    500: "isakmp",
    514: "syslog",
    515: "printer",
    520: "rip",
    521: "ripng",
    546: "dhcpv6-client",
    547: "dhcpv6-server",
    554: "rtsp",
    563: "nntps",
    587: "submission",
    593: "http-rpc-epmap",
    631: "ipp",
    636: "ldaps",
    873: "rsync",
    902: "vmware-auth",
    989: "ftps-data",
    990: "ftps",
    993: "imaps",
    995: "pop3s",
    
    # Registered Ports (1024-49151)
    1080: "socks",
    1194: "openvpn",
    1433: "mssql",
    1434: "mssql-monitor",
    1521: "oracle",
    1723: "pptp",
    1883: "mqtt",
    2049: "nfs",
    2082: "cpanel",
    2083: "cpanel-ssl",
    2086: "whm",
    2087: "whm-ssl",
    2181: "zookeeper",
    2222: "ssh-alt",
    2375: "docker",
    2376: "docker-ssl",
    2379: "etcd-client",
    2380: "etcd-server",
    3000: "grafana",
    3306: "mysql",
    3307: "mysql-alt",
    3389: "rdp",
    3690: "svn",
    4000: "remoteanything",
    4040: "spark-ui",
    4369: "epmd",
    4443: "https-alt",
    4505: "salt-master",
    4506: "salt-master",
    5000: "upnp",
    5001: "synology",
    5060: "sip",
    5061: "sips",
    5432: "postgresql",
    5555: "freeciv",
    5601: "kibana",
    5672: "amqp",
    5900: "vnc",
    5901: "vnc-1",
    5902: "vnc-2",
    5984: "couchdb",
    5985: "winrm-http",
    5986: "winrm-https",
    6000: "x11",
    6379: "redis",
    6380: "redis-alt",
    6443: "kubernetes-api",
    6660: "irc-alt",
    6661: "irc-alt",
    6662: "irc-alt",
    6663: "irc-alt",
    6664: "irc-alt",
    6665: "irc-alt",
    6666: "irc-alt",
    6667: "irc",
    6668: "irc-alt",
    6669: "irc-alt",
    7001: "weblogic",
    7002: "weblogic-ssl",
    7070: "realserver",
    7474: "neo4j",
    8000: "http-alt",
    8001: "http-alt",
    8008: "http-alt",
    8009: "ajp13",
    8080: "http-proxy",
    8081: "http-alt",
    8082: "http-alt",
    8083: "http-alt",
    8084: "http-alt",
    8085: "http-alt",
    8086: "influxdb",
    8087: "riak-pb",
    8088: "http-alt",
    8089: "splunk",
    8090: "http-alt",
    8091: "couchbase",
    8123: "polipo",
    8140: "puppet",
    8161: "activemq",
    8200: "vault",
    8443: "https-alt",
    8500: "consul",
    8761: "eureka",
    8800: "http-alt",
    8880: "http-alt",
    8888: "http-alt",
    8983: "solr",
    9000: "php-fpm",
    9001: "supervisor",
    9042: "cassandra",
    9043: "websphere",
    9060: "websphere-admin",
    9080: "websphere-http",
    9090: "prometheus",
    9091: "transmission",
    9092: "kafka",
    9093: "kafka-alt",
    9100: "jetdirect",
    9200: "elasticsearch",
    9300: "elasticsearch",
    9418: "git",
    9443: "websphere-ssl",
    9999: "abyss",
    10000: "webmin",
    10250: "kubelet",
    10255: "kubelet-readonly",
    11211: "memcached",
    11214: "memcached-alt",
    11215: "memcached-alt",
    15672: "rabbitmq-mgmt",
    16379: "redis-sentinel",
    27017: "mongodb",
    27018: "mongodb-alt",
    27019: "mongodb-alt",
    28015: "rethinkdb",
    29015: "rethinkdb-cluster",
    50000: "jenkins",
    50070: "hdfs-namenode",
    50075: "hdfs-datanode",
}


def get_service_name(port: int) -> str:
    """
    Port numarasına göre servis adını döndürür
    
    Args:
        port: Port numarası
        
    Returns:
        Servis adı veya 'unknown'
    """
    return COMMON_PORTS.get(port, "unknown")


def get_common_ports_list() -> list:
    """
    Yaygın portların listesini döndürür
    
    Returns:
        Yaygın port numaralarının listesi
    """
    return sorted(COMMON_PORTS.keys())


def get_service_by_name(name: str) -> list:
    """
    Servis adına göre port numaralarını döndürür
    
    Args:
        name: Servis adı (örn: 'http', 'ssh')
        
    Returns:
        Eşleşen port numaralarının listesi
    """
    name_lower = name.lower()
    return [port for port, service in COMMON_PORTS.items() 
            if name_lower in service.lower()]
