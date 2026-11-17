/* seedFilter_done.c —— 实验四 Task 1.B 完成版
 * 1) printInfo 注册到全部 5 个 netfilter 钩子，观察各钩子的触发条件；
 * 2) blockUDP：丢弃发往 8.8.8.8:53 的 UDP 包；
 * 3) blockPing：丢弃进入本机的 ICMP echo-request（别人 ping 不通 VM）；
 * 4) blockTelnet：丢弃进入本机的 TCP 23（别人 telnet 不到 VM）。
 */
#include <linux/kernel.h>
#include <linux/module.h>
#include <linux/netfilter.h>
#include <linux/netfilter_ipv4.h>
#include <linux/ip.h>
#include <linux/tcp.h>
#include <linux/udp.h>
#include <linux/icmp.h>
#include <linux/if_ether.h>
#include <linux/inet.h>

static struct nf_hook_ops hookPrintPre, hookPrintIn, hookPrintFwd,
                            hookPrintOut, hookPrintPost;
static struct nf_hook_ops hookBlockUdp, hookBlockPing, hookBlockTelnet;

unsigned int printInfo(void *priv, struct sk_buff *skb,
                       const struct nf_hook_state *state)
{
   struct iphdr *iph;
   char *hook, *protocol;

   if (!skb) return NF_ACCEPT;
   switch (state->hook){
     case NF_INET_LOCAL_IN:     hook = "LOCAL_IN";     break;
     case NF_INET_LOCAL_OUT:    hook = "LOCAL_OUT";    break;
     case NF_INET_PRE_ROUTING:  hook = "PRE_ROUTING";  break;
     case NF_INET_POST_ROUTING: hook = "POST_ROUTING"; break;
     case NF_INET_FORWARD:      hook = "FORWARD";      break;
     default:                   hook = "IMPOSSIBLE";   break;
   }
   iph = ip_hdr(skb);
   switch (iph->protocol){
     case IPPROTO_UDP:  protocol = "UDP";   break;
     case IPPROTO_TCP:  protocol = "TCP";   break;
     case IPPROTO_ICMP: protocol = "ICMP";  break;
     default:           protocol = "OTHER"; break;
   }
   printk(KERN_INFO "*** %s: %pI4 --> %pI4 (%s)\n",
          hook, &(iph->saddr), &(iph->daddr), protocol);
   return NF_ACCEPT;
}

unsigned int blockUDP(void *priv, struct sk_buff *skb,
                      const struct nf_hook_state *state)
{
   struct iphdr *iph;
   struct udphdr *udph;
   u16  port = 53;
   char ip[16] = "8.8.8.8";
   u32  ip_addr;

   if (!skb) return NF_ACCEPT;
   iph = ip_hdr(skb);
   in4_pton(ip, -1, (u8 *)&ip_addr, '\0', NULL);
   if (iph->protocol == IPPROTO_UDP) {
       udph = udp_hdr(skb);
       if (iph->daddr == ip_addr && ntohs(udph->dest) == port){
            printk(KERN_WARNING "*** Dropping UDP to 8.8.8.8:53\n");
            return NF_DROP;
       }
   }
   return NF_ACCEPT;
}

unsigned int blockPing(void *priv, struct sk_buff *skb,
                       const struct nf_hook_state *state)
{
   struct iphdr *iph;
   struct icmphdr *icmph;

   if (!skb) return NF_ACCEPT;
   iph = ip_hdr(skb);
   if (iph->protocol == IPPROTO_ICMP) {
       icmph = icmp_hdr(skb);
       if (icmph->type == ICMP_ECHO) {   /* echo-request */
           printk(KERN_WARNING "*** Dropping ICMP echo-request from %pI4\n", &(iph->saddr));
           return NF_DROP;
       }
   }
   return NF_ACCEPT;
}

unsigned int blockTelnet(void *priv, struct sk_buff *skb,
                         const struct nf_hook_state *state)
{
   struct iphdr *iph;
   struct tcphdr *tcph;

   if (!skb) return NF_ACCEPT;
   iph = ip_hdr(skb);
   if (iph->protocol == IPPROTO_TCP) {
       tcph = tcp_hdr(skb);
       if (ntohs(tcph->dest) == 23) {
           printk(KERN_WARNING "*** Dropping TCP telnet (port 23) from %pI4\n", &(iph->saddr));
           return NF_DROP;
       }
   }
   return NF_ACCEPT;
}

static void reg(struct nf_hook_ops *h, unsigned int (*fn)(void *, struct sk_buff *,
                const struct nf_hook_state *), unsigned int hooknum, int prio)
{
   h->hook = fn;
   h->hooknum = hooknum;
   h->pf = PF_INET;
   h->priority = prio;
   nf_register_net_hook(&init_net, h);
}

int registerFilter(void) {
   printk(KERN_INFO "Registering filters.\n");
   /* 1) printInfo 挂到全部 5 个钩子 */
   reg(&hookPrintPre,  printInfo, NF_INET_PRE_ROUTING,  NF_IP_PRI_FIRST);
   reg(&hookPrintIn,   printInfo, NF_INET_LOCAL_IN,     NF_IP_PRI_FIRST);
   reg(&hookPrintFwd,  printInfo, NF_INET_FORWARD,      NF_IP_PRI_FIRST);
   reg(&hookPrintOut,  printInfo, NF_INET_LOCAL_OUT,    NF_IP_PRI_FIRST);
   reg(&hookPrintPost, printInfo, NF_INET_POST_ROUTING, NF_IP_PRI_FIRST);
   /* 2) 三个过滤钩子 */
   reg(&hookBlockUdp,    blockUDP,    NF_INET_POST_ROUTING, NF_IP_PRI_FIRST + 1);
   reg(&hookBlockPing,   blockPing,   NF_INET_LOCAL_IN,     NF_IP_PRI_FIRST + 1);
   reg(&hookBlockTelnet, blockTelnet, NF_INET_LOCAL_IN,     NF_IP_PRI_FIRST + 1);
   return 0;
}

void removeFilter(void) {
   printk(KERN_INFO "The filters are being removed.\n");
   nf_unregister_net_hook(&init_net, &hookPrintPre);
   nf_unregister_net_hook(&init_net, &hookPrintIn);
   nf_unregister_net_hook(&init_net, &hookPrintFwd);
   nf_unregister_net_hook(&init_net, &hookPrintOut);
   nf_unregister_net_hook(&init_net, &hookPrintPost);
   nf_unregister_net_hook(&init_net, &hookBlockUdp);
   nf_unregister_net_hook(&init_net, &hookBlockPing);
   nf_unregister_net_hook(&init_net, &hookBlockTelnet);
}

module_init(registerFilter);
module_exit(removeFilter);
MODULE_LICENSE("GPL");
